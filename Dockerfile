# Sử dụng base image Python 3.10-slim theo yêu cầu
FROM python:3.10-slim

# Thiết lập biến môi trường tránh sinh file .pyc và log buffer
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Thiết lập thư mục làm việc trong container
WORKDIR /app

# Cài đặt các gói hệ thống cần thiết (nếu có)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Sao chép và cài đặt các thư viện Python từ requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Sao chép toàn bộ mã nguồn dự án vào thư mục làm việc
COPY . .

# Expose cổng 7860 - Cổng tiêu chuẩn bắt buộc của Hugging Face Spaces
EXPOSE 7860

# Thiết lập lệnh CMD để chạy file chính demo_s2.py qua Streamlit
CMD ["streamlit", "run", "demo_s2.py", "--server.port", "7860", "--server.address", "0.0.0.0"]
