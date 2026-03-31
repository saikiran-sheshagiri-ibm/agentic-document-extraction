"""File normalization for document processing."""

import logging
from pathlib import Path
from typing import Literal

from PIL import Image
from pdf2image import convert_from_bytes

logger = logging.getLogger(__name__)


FileType = Literal["pdf", "image", "unknown"]


class FileNormalizer:
    """Normalizer for various file types to standard formats."""

    SUPPORTED_IMAGE_FORMATS = {".jpg", ".jpeg", ".png", ".tiff", ".tif", ".bmp"}
    SUPPORTED_DOCUMENT_FORMATS = {".pdf"}

    def detect_file_type(self, filename: str, content_type: str | None = None) -> FileType:
        """
        Detect file type from filename and content type.

        Args:
            filename: File name
            content_type: MIME type

        Returns:
            Detected file type
        """
        file_ext = Path(filename).suffix.lower()

        if file_ext in self.SUPPORTED_DOCUMENT_FORMATS:
            return "pdf"
        elif file_ext in self.SUPPORTED_IMAGE_FORMATS:
            return "image"
        else:
            return "unknown"

    def normalize_image(self, image_data: bytes, target_format: str = "PNG") -> bytes:
        """
        Normalize image to standard format.

        Args:
            image_data: Raw image data
            target_format: Target format (PNG, JPEG, etc.)

        Returns:
            Normalized image data
        """
        try:
            # Open image
            image = Image.open(BytesIO(image_data))

            # Convert to RGB if necessary
            if image.mode not in ("RGB", "L"):
                image = image.convert("RGB")

            # Save to target format
            output = BytesIO()
            image.save(output, format=target_format)
            return output.getvalue()

        except Exception as e:
            logger.error(f"Failed to normalize image: {e}")
            raise

    def pdf_to_images(self, pdf_data: bytes, dpi: int = 200) -> list[bytes]:
        """
        Convert PDF to images (one per page).

        Args:
            pdf_data: PDF file data
            dpi: DPI for conversion

        Returns:
            List of image data (one per page)
        """
        try:
            # Convert PDF to images
            images = convert_from_bytes(pdf_data, dpi=dpi)

            # Convert to bytes
            image_data_list = []
            for image in images:
                output = BytesIO()
                image.save(output, format="PNG")
                image_data_list.append(output.getvalue())

            logger.info(f"Converted PDF to {len(image_data_list)} images")
            return image_data_list

        except Exception as e:
            logger.error(f"Failed to convert PDF to images: {e}")
            raise

    def get_image_dimensions(self, image_data: bytes) -> tuple[int, int]:
        """
        Get image dimensions.

        Args:
            image_data: Image data

        Returns:
            Tuple of (width, height)
        """
        try:
            image = Image.open(BytesIO(image_data))
            return image.size
        except Exception as e:
            logger.error(f"Failed to get image dimensions: {e}")
            raise

    def validate_file(self, file_data: bytes, filename: str, max_size_mb: int = 50) -> tuple[bool, str | None]:
        """
        Validate file for processing.

        Args:
            file_data: File data
            filename: File name
            max_size_mb: Maximum file size in MB

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check file size
        size_mb = len(file_data) / (1024 * 1024)
        if size_mb > max_size_mb:
            return False, f"File size {size_mb:.2f}MB exceeds maximum {max_size_mb}MB"

        # Check file type
        file_type = self.detect_file_type(filename)
        if file_type == "unknown":
            return False, f"Unsupported file type: {Path(filename).suffix}"

        return True, None


from io import BytesIO
