import React, { useEffect, useState } from 'react';

/// <reference types="node" />

interface DownloadProgressProps {
    sessionId: string;
    onComplete: () => void;
    onError: (error: string) => void;
}

interface ProgressData {
    status: string;
    percentage: number;
    downloaded_bytes?: number;
    total_bytes?: number;
    speed?: number;
    speed_formatted?: string;
    eta?: number;
    eta_formatted?: string;
    filename?: string;
    error?: string;
    file_path?: string;
}

const DownloadProgress: React.FC<DownloadProgressProps> = ({ sessionId, onComplete, onError }) => {
    const [progress, setProgress] = useState<ProgressData>({
        status: 'initializing',
        percentage: 0
    });

    useEffect(() => {
        let intervalId: ReturnType<typeof setInterval>;

        const pollProgress = async () => {
            try {
                const response = await fetch(`http://localhost:5000/download/progress/${sessionId}`);
                const data: ProgressData = await response.json();

                setProgress(data);

                // Handle completion
                if (data.status === 'completed') {
                    clearInterval(intervalId);
                    onComplete();
                }

                // Handle error
                if (data.status === 'error') {
                    clearInterval(intervalId);
                    onError(data.error || 'Unknown error occurred');
                }
            } catch (error) {
                console.error('Error polling progress:', error);
            }
        };

        // Poll every 500ms
        intervalId = setInterval(pollProgress, 500);

        // Initial poll
        pollProgress();

        // Cleanup
        return () => {
            if (intervalId) {
                clearInterval(intervalId);
            }
        };
    }, [sessionId, onComplete, onError]);

    const getStatusText = () => {
        switch (progress.status) {
            case 'initializing':
                return 'Initializing download...';
            case 'queued':
                return 'Queued...';
            case 'downloading':
                return 'Downloading...';
            case 'finished':
                return 'Processing...';
            case 'completed':
                return 'Complete!';
            case 'error':
                return 'Error';
            default:
                return progress.status;
        }
    };

    const formatBytes = (bytes: number) => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
    };

    return (
        <div className="w-full max-w-2xl mx-auto p-6 bg-white rounded-lg shadow-lg">
            {/* Status Header */}
            <div className="mb-4">
                <div className="flex justify-between items-center mb-2">
                    <h3 className="text-lg font-semibold text-gray-800">
                        {getStatusText()}
                    </h3>
                    <span className="text-2xl font-bold text-blue-600">
                        {Math.round(progress.percentage)}%
                    </span>
                </div>

                {progress.filename && (
                    <p className="text-sm text-gray-600 truncate">
                        {progress.filename}
                    </p>
                )}
            </div>

            {/* Progress Bar */}
            <div className="relative w-full h-4 bg-gray-200 rounded-full overflow-hidden mb-4">
                <div
                    className="absolute top-0 left-0 h-full bg-gradient-to-r from-blue-500 to-blue-600 transition-all duration-300 ease-out"
                    style={{ width: `${progress.percentage}%` }}
                >
                    <div className="absolute inset-0 bg-white opacity-20 animate-pulse"></div>
                </div>
            </div>

            {/* Download Stats */}
            {progress.status === 'downloading' && (
                <div className="grid grid-cols-3 gap-4 text-sm">
                    {progress.downloaded_bytes !== undefined && progress.total_bytes !== undefined && (
                        <div>
                            <p className="text-gray-500">Downloaded</p>
                            <p className="font-semibold text-gray-800">
                                {formatBytes(progress.downloaded_bytes)} / {formatBytes(progress.total_bytes)}
                            </p>
                        </div>
                    )}

                    {progress.speed_formatted && (
                        <div>
                            <p className="text-gray-500">Speed</p>
                            <p className="font-semibold text-gray-800">{progress.speed_formatted}</p>
                        </div>
                    )}

                    {progress.eta_formatted && (
                        <div>
                            <p className="text-gray-500">ETA</p>
                            <p className="font-semibold text-gray-800">{progress.eta_formatted}</p>
                        </div>
                    )}
                </div>
            )}

            {/* Error Message */}
            {progress.status === 'error' && progress.error && (
                <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
                    <p className="text-red-800 text-sm">
                        <span className="font-semibold">Error:</span> {progress.error}
                    </p>
                </div>
            )}

            {/* Success Message */}
            {progress.status === 'completed' && (
                <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-lg">
                    <p className="text-green-800 text-sm font-semibold">
                        ✓ Download completed successfully!
                    </p>
                </div>
            )}
        </div>
    );
};

export default DownloadProgress;
