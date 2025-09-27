# ベースイメージ（必要に応じてpython:3.11-slim などに変更）
FROM python:3.11-slim

# 作業ディレクトリ
WORKDIR /app

# 必要なシステムパッケージ（ビルドやSSLなど）
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Poetry や pip のキャッシュで問題がでる場合はここに入れる(省略可)

# 依存ファイルをコピーしてインストール
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# アプリ本体をコピー（.env は絶対にイメージに含めない）
COPY . /app

# 起動コマンド（Botのエントリポイント）
CMD ["python", "bot.py"]
