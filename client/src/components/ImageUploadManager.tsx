"use client";

import React, { useState, useRef } from "react";
import { 
  useUploadPropertyImagesMutation, 
  useDeletePropertyImageMutation, 
  useReorderPropertyImagesMutation 
} from "@/state/api";
import { Button } from "@/components/ui/button";
import { 
  Upload, 
  X, 
  Image as ImageIcon, 
  Trash2, 
  GripVertical,
  Plus,
  AlertCircle,
  CheckCircle
} from "lucide-react";

interface ImageUploadManagerProps {
  propertyId: number;
  images: string[];
  onImagesUpdate?: () => void;
}

const ImageUploadManager: React.FC<ImageUploadManagerProps> = ({
  propertyId,
  images,
  onImagesUpdate
}) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [draggedIndex, setDraggedIndex] = useState<number | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<string>("");

  const [uploadImages] = useUploadPropertyImagesMutation();
  const [deleteImage] = useDeletePropertyImageMutation();
  const [reorderImages] = useReorderPropertyImagesMutation();

  const handleFileSelect = async (files: FileList | null) => {
    if (!files || files.length === 0) return;

    // Validate files
    const validFiles = Array.from(files).filter(file => {
      const isValidType = file.type.startsWith('image/');
      const isValidSize = file.size <= 16 * 1024 * 1024; // 16MB
      return isValidType && isValidSize;
    });

    if (validFiles.length === 0) {
      alert('Please select valid image files (max 16MB each)');
      return;
    }

    if (validFiles.length !== files.length) {
      alert(`${files.length - validFiles.length} files were skipped (invalid type or too large)`);
    }

    setUploading(true);
    setUploadProgress(`Preparing to upload ${validFiles.length} image(s)...`);

    try {
      const formData = new FormData();
      formData.append('property_id', propertyId.toString());
      
      validFiles.forEach((file, index) => {
        formData.append('images', file);
      });

      setUploadProgress(`Uploading ${validFiles.length} image(s)...`);
      
      await uploadImages({ propertyId, formData }).unwrap();
      
      setUploadProgress(`Successfully uploaded ${validFiles.length} image(s)!`);
      
      // Clear the file input
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
      
      // Refresh images
      if (onImagesUpdate) {
        onImagesUpdate();
      }

      // Clear success message after 2 seconds
      setTimeout(() => {
        setUploadProgress("");
      }, 2000);

    } catch (error: any) {
      console.error('Upload error:', error);
      setUploadProgress("");
      alert(error?.data?.message || 'Error uploading images. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  const handleDeleteImage = async (imageUrl: string) => {
    if (!confirm('Are you sure you want to delete this image?')) return;

    try {
      await deleteImage({ propertyId, imageUrl }).unwrap();
      
      if (onImagesUpdate) {
        onImagesUpdate();
      }
    } catch (error: any) {
      console.error('Delete error:', error);
      alert(error?.data?.message || 'Error deleting image. Please try again.');
    }
  };

  const handleDragStart = (e: React.DragEvent, index: number) => {
    setDraggedIndex(index);
    e.dataTransfer.effectAllowed = 'move';
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
  };

  const handleDrop = async (e: React.DragEvent, dropIndex: number) => {
    e.preventDefault();
    
    if (draggedIndex === null || draggedIndex === dropIndex) {
      setDraggedIndex(null);
      return;
    }

    // Create new order
    const newOrder = [...images];
    const [draggedItem] = newOrder.splice(draggedIndex, 1);
    newOrder.splice(dropIndex, 0, draggedItem);

    try {
      await reorderImages({ propertyId, imageOrder: newOrder }).unwrap();
      
      if (onImagesUpdate) {
        onImagesUpdate();
      }
    } catch (error: any) {
      console.error('Reorder error:', error);
      alert(error?.data?.message || 'Error reordering images. Please try again.');
    }

    setDraggedIndex(null);
  };

  const getImageUrl = (imagePath: string) => {
    // If it's already a full URL, return as is
    if (imagePath.startsWith('http')) return imagePath;
    
    // If it's a relative path, construct full URL
    const baseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:5000';
    return `${baseUrl}${imagePath}`;
  };

  return (
    <div className="space-y-6">
      {/* Upload Section */}
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-6">
        <div className="text-center">
          <ImageIcon className="mx-auto h-12 w-12 text-gray-400" />
          <div className="mt-4">
            <label htmlFor="image-upload" className="cursor-pointer">
              <span className="text-lg font-medium text-gray-900">Upload property images</span>
              <p className="text-sm text-gray-500 mt-1">
                PNG, JPG, GIF up to 16MB each
              </p>
            </label>
            <input
              ref={fileInputRef}
              id="image-upload"
              type="file"
              multiple
              accept="image/*"
              onChange={(e) => handleFileSelect(e.target.files)}
              className="hidden"
              disabled={uploading}
            />
          </div>
          <div className="mt-4">
            <Button
              onClick={() => fileInputRef.current?.click()}
              disabled={uploading}
              className="inline-flex items-center"
            >
              {uploading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Uploading...
                </>
              ) : (
                <>
                  <Plus className="w-4 h-4 mr-2" />
                  Select Images
                </>
              )}
            </Button>
          </div>
        </div>

        {/* Upload Progress */}
        {uploadProgress && (
          <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <div className="flex items-center">
              {uploadProgress.includes('Successfully') ? (
                <CheckCircle className="w-5 h-5 text-green-500 mr-2" />
              ) : (
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500 mr-2"></div>
              )}
              <span className="text-sm text-blue-700">{uploadProgress}</span>
            </div>
          </div>
        )}
      </div>

      {/* Images Grid */}
      {images && images.length > 0 ? (
        <div>
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-gray-900">
              Property Images ({images.length})
            </h3>
            <p className="text-sm text-gray-500">
              Drag to reorder • First image is the main photo
            </p>
          </div>
          
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {images.map((image, index) => (
              <div
                key={image}
                draggable
                onDragStart={(e) => handleDragStart(e, index)}
                onDragOver={handleDragOver}
                onDrop={(e) => handleDrop(e, index)}
                className={`relative group bg-white border-2 rounded-lg overflow-hidden transition-all duration-200 ${
                  index === 0 
                    ? 'border-blue-500 ring-2 ring-blue-200' 
                    : 'border-gray-200 hover:border-gray-300'
                } ${draggedIndex === index ? 'opacity-50' : ''}`}
              >
                {/* Main Photo Badge */}
                {index === 0 && (
                  <div className="absolute top-2 left-2 z-10 bg-blue-500 text-white text-xs px-2 py-1 rounded-full">
                    Main Photo
                  </div>
                )}

                {/* Drag Handle */}
                <div className="absolute top-2 right-2 z-10 opacity-0 group-hover:opacity-100 transition-opacity cursor-move">
                  <div className="bg-black bg-opacity-50 text-white p-1 rounded">
                    <GripVertical className="w-4 h-4" />
                  </div>
                </div>

                {/* Delete Button */}
                <button
                  onClick={() => handleDeleteImage(image)}
                  className="absolute top-2 right-8 z-10 opacity-0 group-hover:opacity-100 transition-opacity bg-red-500 text-white p-1 rounded hover:bg-red-600"
                >
                  <Trash2 className="w-4 h-4" />
                </button>

                {/* Image */}
                <div className="aspect-video relative">
                  <img
                    src={getImageUrl(image)}
                    alt={`Property image ${index + 1}`}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      // Fallback for broken images
                      const target = e.target as HTMLImageElement;
                      target.src = '/placeholder.jpg';
                    }}
                  />
                </div>

                {/* Image Info */}
                <div className="p-3 bg-gray-50">
                  <p className="text-sm text-gray-600">
                    Image {index + 1} {index === 0 ? '(Main)' : ''}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="text-center py-8 bg-gray-50 rounded-lg">
          <ImageIcon className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-sm font-medium text-gray-900">No images uploaded</h3>
          <p className="mt-1 text-sm text-gray-500">
            Upload some images to showcase this property
          </p>
        </div>
      )}
    </div>
  );
};

export default ImageUploadManager;