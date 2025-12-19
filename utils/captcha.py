from captcha.image import ImageCaptcha
from PIL import Image
import io
import random
import string
from typing import Tuple
import base64

class CaptchaService:
    # 生成随机字符串作为验证码
    @staticmethod
    def generate_captcha_text(length: int = 4) -> str:
        # 可以使用的字符集：大写字母 + 数字
        chars = string.ascii_uppercase + string.digits
        return ''.join(random.choice(chars) for _ in range(length))
    
    # 生成验证码图片
    @staticmethod
    def generate_captcha_image(text: str) -> Tuple[bytes, str]:
        # 创建验证码图片生成器
        image = ImageCaptcha(width=120, height=60)
        
        # 生成图片
        img = image.generate_image(text)
        
        # 将图片转换为bytes
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        
        return buffer.getvalue(), text
    
    # 将验证码图片转换为base64格式（用于在网页中直接显示）
    @staticmethod
    def captcha_to_base64(image_bytes: bytes) -> str:
        base64_encoded = base64.b64encode(image_bytes).decode('utf-8')
        return f"data:image/png;base64,{base64_encoded}"
    
    # 验证验证码是否正确
    @staticmethod
    def validate_captcha(input_text: str, stored_text: str) -> bool:
        # 忽略大小写验证
        return input_text.upper() == stored_text.upper()

# 创建服务实例
captcha_service = CaptchaService()