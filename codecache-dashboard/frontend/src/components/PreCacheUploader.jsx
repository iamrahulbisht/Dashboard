import React, { useState, useCallback } from 'react';
import { motion } from 'framer-motion';
import { useDropzone } from 'react-dropzone';
import { FiUpload, FiFile, FiCheck, FiX, FiLoader } from 'react-icons/fi';
import toast from 'react-hot-toast';

const PreCacheUploader = () => {
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const onDrop = useCallback(async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    // Check file type
    const allowedTypes = [
      'package.json',
      'package-lock.json',
      'requirements.txt',
      'pom.xml',
      'Dockerfile',
      'yarn.lock',
      'composer.json'
    ];

    const isAllowed = allowedTypes.some(type => 
      file.name.toLowerCase().includes(type.toLowerCase())
    );

    if (!isAllowed) {
      toast.error('Unsupported file type. Please upload a dependency file.');
      return;
    }

    setIsUploading(true);
    setUploadProgress(0);

    try {
      // Simulate upload progress
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 10;
        });
      }, 200);

      // Simulate API call
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('/api/cache/precache', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      clearInterval(progressInterval);
      setUploadProgress(100);

      if (response.ok) {
        const newFile = {
          id: result.task_id,
          name: file.name,
          size: file.size,
          type: file.type,
          status: 'processing',
          taskId: result.task_id,
          uploadedAt: new Date().toISOString()
        };

        setUploadedFiles(prev => [newFile, ...prev]);
        toast.success('File uploaded successfully! Pre-caching started.');
        
        // Start monitoring task progress
        monitorTaskProgress(result.task_id);
      } else {
        throw new Error(result.error || 'Upload failed');
      }
    } catch (error) {
      console.error('Upload error:', error);
      toast.error(error.message || 'Upload failed');
    } finally {
      setIsUploading(false);
      setUploadProgress(0);
    }
  }, []);

  const monitorTaskProgress = async (taskId) => {
    const checkProgress = async () => {
      try {
        const response = await fetch(`/api/cache/precache/status/${taskId}`);
        const status = await response.json();

        setUploadedFiles(prev => prev.map(file => 
          file.taskId === taskId 
            ? { ...file, status: status.status, progress: status.completed }
            : file
        ));

        if (status.status === 'completed') {
          toast.success(`Pre-caching completed! ${status.completed} packages cached.`);
        } else if (status.status === 'failed') {
          toast.error('Pre-caching failed: ' + (status.error || 'Unknown error'));
        } else if (status.status === 'processing') {
          // Continue monitoring
          setTimeout(checkProgress, 2000);
        }
      } catch (error) {
        console.error('Error checking progress:', error);
      }
    };

    setTimeout(checkProgress, 1000);
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/json': ['.json'],
      'text/plain': ['.txt'],
      'application/xml': ['.xml'],
      'text/x-dockerfile': ['Dockerfile'],
      'application/x-yarn': ['.lock']
    },
    multiple: false,
    disabled: isUploading
  });

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  const getFileIcon = (filename) => {
    if (filename.includes('package.json')) return '📦';
    if (filename.includes('package-lock.json')) return '🔒';
    if (filename.includes('requirements.txt')) return '🐍';
    if (filename.includes('pom.xml')) return '☕';
    if (filename.includes('Dockerfile')) return '🐳';
    if (filename.includes('yarn.lock')) return '🧶';
    if (filename.includes('composer.json')) return '🎼';
    return '📄';
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <FiCheck className="w-4 h-4 text-green-500" />;
      case 'failed':
        return <FiX className="w-4 h-4 text-red-500" />;
      case 'processing':
        return <FiLoader className="w-4 h-4 text-blue-500 animate-spin" />;
      default:
        return <FiFile className="w-4 h-4 text-gray-500" />;
    }
  };

  return (
    <div className="space-y-4">
      {/* Upload Zone */}
      <motion.div
        {...getRootProps()}
        className={`
          relative border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-all duration-300
          ${isDragActive 
            ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20' 
            : 'border-gray-300 dark:border-gray-600 hover:border-blue-400 hover:bg-gray-50 dark:hover:bg-gray-700/50'
          }
          ${isUploading ? 'pointer-events-none opacity-50' : ''}
        `}
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
      >
        <input {...getInputProps()} />
        
        <div className="space-y-4">
          <motion.div
            animate={{ 
              rotate: isDragActive ? 360 : 0,
              scale: isDragActive ? 1.1 : 1
            }}
            transition={{ duration: 0.3 }}
            className="w-16 h-16 mx-auto bg-gradient-to-r from-blue-500 to-purple-600 rounded-full flex items-center justify-center"
          >
            <FiUpload className="w-8 h-8 text-white" />
          </motion.div>
          
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              {isDragActive ? 'Drop your file here' : 'Drop dependency files here'}
            </h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Supports: package.json, requirements.txt, pom.xml, Dockerfile, yarn.lock
            </p>
          </div>

          {isUploading && (
            <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
              <motion.div
                className="bg-blue-500 h-2 rounded-full"
                initial={{ width: 0 }}
                animate={{ width: `${uploadProgress}%` }}
                transition={{ duration: 0.3 }}
              />
            </div>
          )}
        </div>
      </motion.div>

      {/* Uploaded Files */}
      {uploadedFiles.length > 0 && (
        <div className="space-y-3">
          <h4 className="text-sm font-medium text-gray-900 dark:text-white">
            Recent Uploads
          </h4>
          {uploadedFiles.slice(0, 3).map((file) => (
            <motion.div
              key={file.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg"
            >
              <div className="flex items-center space-x-3">
                <span className="text-2xl">{getFileIcon(file.name)}</span>
                <div>
                  <p className="text-sm font-medium text-gray-900 dark:text-white">
                    {file.name}
                  </p>
                  <p className="text-xs text-gray-600 dark:text-gray-400">
                    {formatFileSize(file.size)} • {new Date(file.uploadedAt).toLocaleTimeString()}
                  </p>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                {getStatusIcon(file.status)}
                <span className="text-xs text-gray-600 dark:text-gray-400 capitalize">
                  {file.status}
                </span>
              </div>
            </motion.div>
          ))}
        </div>
      )}

      {/* Info */}
      <div className="text-xs text-gray-600 dark:text-gray-400 space-y-1">
        <p>• Upload dependency files to pre-cache all packages</p>
        <p>• Reduces install time from minutes to seconds</p>
        <p>• Supports npm, PyPI, Maven, Docker, and more</p>
      </div>
    </div>
  );
};

export default PreCacheUploader;
