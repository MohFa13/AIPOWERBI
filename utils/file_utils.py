"""
File Utilities Module

Provides utility functions for file handling, validation, and processing
used throughout the Power BI dashboard generator application.
"""

import os
import io
import tempfile
import zipfile
import json
import base64
import mimetypes
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
import logging
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FileUtils:
    """
    Utility class for file operations and validations
    """
    
    def __init__(self):
        """Initialize file utilities"""
        self.supported_data_formats = ['.csv', '.xlsx', '.xls']
        self.supported_export_formats = ['.pbit', '.pbix', '.json']
        self.max_file_size = 200 * 1024 * 1024  # 200MB
        
    def validate_file_upload(self, uploaded_file) -> Dict[str, Any]:
        """
        Validate uploaded file for size, type, and basic integrity
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            Dict[str, Any]: Validation results with status and details
        """
        try:
            validation_result = {
                "is_valid": True,
                "errors": [],
                "warnings": [],
                "file_info": {}
            }
            
            if uploaded_file is None:
                validation_result["is_valid"] = False
                validation_result["errors"].append("No file uploaded")
                return validation_result
            
            # Get file information
            file_info = {
                "name": uploaded_file.name,
                "size": uploaded_file.size,
                "type": uploaded_file.type,
                "extension": os.path.splitext(uploaded_file.name)[1].lower()
            }
            validation_result["file_info"] = file_info
            
            # Check file size
            if uploaded_file.size > self.max_file_size:
                validation_result["is_valid"] = False
                validation_result["errors"].append(
                    f"File size ({uploaded_file.size / 1024 / 1024:.2f} MB) exceeds maximum limit of {self.max_file_size / 1024 / 1024} MB"
                )
            
            # Check file extension
            if file_info["extension"] not in self.supported_data_formats:
                validation_result["is_valid"] = False
                validation_result["errors"].append(
                    f"Unsupported file format: {file_info['extension']}. Supported formats: {', '.join(self.supported_data_formats)}"
                )
            
            # Check if file is empty
            if uploaded_file.size == 0:
                validation_result["is_valid"] = False
                validation_result["errors"].append("File is empty")
            
            # Basic file integrity check
            try:
                uploaded_file.seek(0)
                first_chunk = uploaded_file.read(1024)  # Read first 1KB
                uploaded_file.seek(0)  # Reset file pointer
                
                if not first_chunk:
                    validation_result["is_valid"] = False
                    validation_result["errors"].append("File appears to be corrupted or empty")
                
            except Exception as e:
                validation_result["warnings"].append(f"Could not perform integrity check: {str(e)}")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Error validating file upload: {e}")
            return {
                "is_valid": False,
                "errors": [f"Validation error: {str(e)}"],
                "warnings": [],
                "file_info": {}
            }
    
    def get_file_hash(self, file_content: bytes) -> str:
        """
        Generate SHA-256 hash of file content
        
        Args:
            file_content: File content as bytes
            
        Returns:
            str: SHA-256 hash hexdigest
        """
        try:
            return hashlib.sha256(file_content).hexdigest()
        except Exception as e:
            logger.error(f"Error generating file hash: {e}")
            return ""
    
    def create_temp_file(self, content: Union[str, bytes], 
                        suffix: str = "", prefix: str = "temp_") -> str:
        """
        Create a temporary file with given content
        
        Args:
            content: File content (string or bytes)
            suffix: File suffix/extension
            prefix: File prefix
            
        Returns:
            str: Path to temporary file
        """
        try:
            with tempfile.NamedTemporaryFile(mode='wb' if isinstance(content, bytes) else 'w', 
                                           suffix=suffix, prefix=prefix, delete=False) as temp_file:
                temp_file.write(content)
                return temp_file.name
                
        except Exception as e:
            logger.error(f"Error creating temporary file: {e}")
            raise
    
    def read_file_safely(self, file_path: str, encoding: str = 'utf-8') -> Optional[str]:
        """
        Safely read file content with error handling
        
        Args:
            file_path: Path to file
            encoding: File encoding
            
        Returns:
            Optional[str]: File content or None if error
        """
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                return file.read()
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return None
    
    def write_file_safely(self, file_path: str, content: str, 
                         encoding: str = 'utf-8', create_dirs: bool = True) -> bool:
        """
        Safely write content to file with error handling
        
        Args:
            file_path: Target file path
            content: Content to write
            encoding: File encoding
            create_dirs: Whether to create parent directories
            
        Returns:
            bool: Success status
        """
        try:
            if create_dirs:
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                
            with open(file_path, 'w', encoding=encoding) as file:
                file.write(content)
                return True
                
        except Exception as e:
            logger.error(f"Error writing file {file_path}: {e}")
            return False
    
    def validate_json_structure(self, json_content: str, 
                              required_keys: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Validate JSON content structure
        
        Args:
            json_content: JSON string to validate
            required_keys: List of required keys in JSON
            
        Returns:
            Dict[str, Any]: Validation results
        """
        try:
            result = {
                "is_valid": True,
                "errors": [],
                "parsed_data": None
            }
            
            # Try to parse JSON
            try:
                parsed_data = json.loads(json_content)
                result["parsed_data"] = parsed_data
            except json.JSONDecodeError as e:
                result["is_valid"] = False
                result["errors"].append(f"Invalid JSON format: {str(e)}")
                return result
            
            # Check required keys
            if required_keys and isinstance(parsed_data, dict):
                missing_keys = [key for key in required_keys if key not in parsed_data]
                if missing_keys:
                    result["is_valid"] = False
                    result["errors"].append(f"Missing required keys: {', '.join(missing_keys)}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error validating JSON structure: {e}")
            return {
                "is_valid": False,
                "errors": [f"Validation error: {str(e)}"],
                "parsed_data": None
            }
    
    def create_zip_archive(self, files_dict: Dict[str, Union[str, bytes]], 
                          compression: int = zipfile.ZIP_DEFLATED) -> bytes:
        """
        Create ZIP archive from files dictionary
        
        Args:
            files_dict: Dictionary mapping file paths to content
            compression: Compression method
            
        Returns:
            bytes: ZIP archive content
        """
        try:
            buffer = io.BytesIO()
            
            with zipfile.ZipFile(buffer, 'w', compression) as zip_file:
                for file_path, content in files_dict.items():
                    if isinstance(content, str):
                        content = content.encode('utf-8')
                    zip_file.writestr(file_path, content)
            
            buffer.seek(0)
            return buffer.read()
            
        except Exception as e:
            logger.error(f"Error creating ZIP archive: {e}")
            raise
    
    def extract_zip_archive(self, zip_content: bytes) -> Dict[str, bytes]:
        """
        Extract ZIP archive content
        
        Args:
            zip_content: ZIP file content as bytes
            
        Returns:
            Dict[str, bytes]: Dictionary mapping file paths to content
        """
        try:
            files_dict = {}
            buffer = io.BytesIO(zip_content)
            
            with zipfile.ZipFile(buffer, 'r') as zip_file:
                for file_info in zip_file.infolist():
                    if not file_info.is_dir():
                        files_dict[file_info.filename] = zip_file.read(file_info)
            
            return files_dict
            
        except Exception as e:
            logger.error(f"Error extracting ZIP archive: {e}")
            return {}
    
    def get_mime_type(self, file_path: str) -> str:
        """
        Get MIME type for file
        
        Args:
            file_path: File path or filename
            
        Returns:
            str: MIME type
        """
        try:
            mime_type, _ = mimetypes.guess_type(file_path)
            return mime_type or 'application/octet-stream'
        except Exception as e:
            logger.error(f"Error getting MIME type for {file_path}: {e}")
            return 'application/octet-stream'
    
    def encode_file_for_download(self, content: Union[str, bytes], 
                                filename: str) -> Tuple[bytes, str]:
        """
        Encode file content for download
        
        Args:
            content: File content
            filename: Target filename
            
        Returns:
            Tuple[bytes, str]: (encoded_content, mime_type)
        """
        try:
            if isinstance(content, str):
                content = content.encode('utf-8')
            
            mime_type = self.get_mime_type(filename)
            return content, mime_type
            
        except Exception as e:
            logger.error(f"Error encoding file for download: {e}")
            raise
    
    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename by removing/replacing invalid characters
        
        Args:
            filename: Original filename
            
        Returns:
            str: Sanitized filename
        """
        try:
            # Remove or replace invalid characters
            invalid_chars = '<>:"/\\|?*'
            sanitized = filename
            
            for char in invalid_chars:
                sanitized = sanitized.replace(char, '_')
            
            # Remove multiple consecutive underscores
            while '__' in sanitized:
                sanitized = sanitized.replace('__', '_')
            
            # Remove leading/trailing underscores and dots
            sanitized = sanitized.strip('_.')
            
            # Ensure filename is not empty
            if not sanitized:
                sanitized = "file"
            
            # Limit filename length
            if len(sanitized) > 255:
                name, ext = os.path.splitext(sanitized)
                sanitized = name[:255-len(ext)] + ext
            
            return sanitized
            
        except Exception as e:
            logger.error(f"Error sanitizing filename: {e}")
            return "sanitized_file"
    
    def get_file_extension(self, filename: str) -> str:
        """
        Get file extension from filename
        
        Args:
            filename: Filename
            
        Returns:
            str: File extension (including dot)
        """
        return os.path.splitext(filename)[1].lower()
    
    def format_file_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format
        
        Args:
            size_bytes: File size in bytes
            
        Returns:
            str: Formatted file size
        """
        try:
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size_bytes < 1024.0:
                    return f"{size_bytes:.1f} {unit}"
                size_bytes /= 1024.0
            return f"{size_bytes:.1f} TB"
            
        except Exception as e:
            logger.error(f"Error formatting file size: {e}")
            return f"{size_bytes} B"
    
    def create_download_response(self, content: Union[str, bytes], 
                               filename: str, 
                               content_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Create download response dictionary for Streamlit
        
        Args:
            content: File content
            filename: Download filename
            content_type: MIME content type
            
        Returns:
            Dict[str, Any]: Download response data
        """
        try:
            if isinstance(content, str):
                content = content.encode('utf-8')
            
            if content_type is None:
                content_type = self.get_mime_type(filename)
            
            return {
                "data": content,
                "file_name": self.sanitize_filename(filename),
                "mime": content_type,
                "size": len(content),
                "size_formatted": self.format_file_size(len(content))
            }
            
        except Exception as e:
            logger.error(f"Error creating download response: {e}")
            raise
    
    def validate_powerbi_file(self, file_content: bytes, file_type: str) -> Dict[str, Any]:
        """
        Validate Power BI file content
        
        Args:
            file_content: File content as bytes
            file_type: Expected file type ('pbit' or 'pbix')
            
        Returns:
            Dict[str, Any]: Validation results
        """
        try:
            result = {
                "is_valid": True,
                "errors": [],
                "warnings": [],
                "file_structure": {}
            }
            
            # Check if file is a valid ZIP archive
            try:
                buffer = io.BytesIO(file_content)
                with zipfile.ZipFile(buffer, 'r') as zip_file:
                    file_list = zip_file.namelist()
                    result["file_structure"]["files"] = file_list
                    
                    # Check for required Power BI files
                    required_files = {
                        'pbit': ['Report/Layout', 'Metadata', 'Version'],
                        'pbix': ['Report/Layout', 'DataModel', 'Metadata']
                    }
                    
                    expected_files = required_files.get(file_type, [])
                    missing_files = [f for f in expected_files if f not in file_list]
                    
                    if missing_files:
                        result["warnings"].append(f"Missing expected files: {', '.join(missing_files)}")
                    
                    # Try to validate Layout file if present
                    if 'Report/Layout' in file_list:
                        try:
                            layout_content = zip_file.read('Report/Layout')
                            json.loads(layout_content.decode('utf-8'))
                        except Exception:
                            result["warnings"].append("Layout file may be corrupted or invalid")
                    
            except zipfile.BadZipFile:
                result["is_valid"] = False
                result["errors"].append("File is not a valid ZIP archive")
            
            return result
            
        except Exception as e:
            logger.error(f"Error validating Power BI file: {e}")
            return {
                "is_valid": False,
                "errors": [f"Validation error: {str(e)}"],
                "warnings": [],
                "file_structure": {}
            }
    
    def cleanup_temp_files(self, file_paths: List[str]) -> None:
        """
        Clean up temporary files
        
        Args:
            file_paths: List of file paths to delete
        """
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.unlink(file_path)
                    logger.debug(f"Cleaned up temporary file: {file_path}")
            except Exception as e:
                logger.warning(f"Could not clean up temporary file {file_path}: {e}")
    
    def get_dataset_info(self, dataset: pd.DataFrame) -> Dict[str, Any]:
        """
        Get comprehensive information about a dataset
        
        Args:
            dataset: Pandas DataFrame
            
        Returns:
            Dict[str, Any]: Dataset information
        """
        try:
            return {
                "shape": {
                    "rows": int(dataset.shape[0]),
                    "columns": int(dataset.shape[1])
                },
                "dtypes": {col: str(dtype) for col, dtype in dataset.dtypes.items()},
                "memory_usage": {
                    "total_mb": float(dataset.memory_usage(deep=True).sum() / 1024 / 1024),
                    "per_column": {col: float(dataset[col].memory_usage(deep=True) / 1024) 
                                  for col in dataset.columns}
                },
                "null_counts": {col: int(dataset[col].isnull().sum()) 
                               for col in dataset.columns},
                "unique_counts": {col: int(dataset[col].nunique()) 
                                 for col in dataset.columns},
                "sample_data": dataset.head().to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"Error getting dataset info: {e}")
            return {"error": str(e)}
