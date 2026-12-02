import io
import base64
import numpy as np
from PIL import Image

def decode_raw_binary(byte_array, width, height, mode="L", offset=0, bit_order="big"):
    """
    Converts raw JS Uint8Array bytes into a base64 PNG image.
    
    Parameters:
    - byte_array: Raw bytes passed from JavaScript
    - width (int): Target image width
    - height (int): Target image height
    - mode (str): '1' (1-bit B&W), 'L' (8-bit Grayscale), 'RGB' (24-bit), 'RGBA' (32-bit)
    - offset (int): Number of header/junk bytes to skip at the start
    - bit_order (str): 'big' or 'little' endian bit unpacking for 1-bit images
    """
    # Convert JS proxy buffer to Python bytes
    raw_bytes = bytes(byte_array)[offset:]
    
    if mode == "1":
        # Unpack bits into individual pixels (0 or 255)
        np_bytes = np.frombuffer(raw_bytes, dtype=np.uint8)
        bits = np.unpackbits(np_bytes, bitorder=bit_order)
        required_pixels = width * height
        
        # Pad with zeros if file is smaller than dimensions, or truncate if larger
        if len(bits) < required_pixels:
            bits = np.pad(bits, (0, required_pixels - len(bits)), constant_values=0)
        else:
            bits = bits[:required_pixels]
            
        pixel_matrix = (bits * 255).reshape((height, width)).astype(np.uint8)
        img = Image.fromarray(pixel_matrix, mode="L")
        
    else:
        # Calculate bytes per pixel based on color mode
        channels = {"L": 1, "RGB": 3, "RGBA": 4}.get(mode, 1)
        required_bytes = width * height * channels
        
        # Pad or slice raw bytes to match exact target dimensions
        if len(raw_bytes) < required_bytes:
            raw_bytes = raw_bytes + b"\x00" * (required_bytes - len(raw_bytes))
        else:
            raw_bytes = raw_bytes[:required_bytes]
            
        img = Image.frombytes(mode, (width, height), raw_bytes)

    # Export image to memory buffer as PNG
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    encoded_img = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{encoded_img}"
