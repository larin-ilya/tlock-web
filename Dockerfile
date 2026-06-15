# Используем легкий образ Python
FROM python:3.10-alpine
WORKDIR /app

# Устанавливаем Flask, корневые сертификаты и утилиты для скачивания/распаковки
RUN apk add --no-cache ca-certificates curl tar && \
    pip install --no-cache-dir Flask

# Скачиваем готовый бинарник tle версии 1.2.0 из GitHub Releases
# Примечание: Если у вас Ubuntu на архитектуре ARM64, замените amd64 на arm64 в ссылке ниже
RUN mkdir -p /tmp/tlock && \
    curl -sSL https://github.com/drand/tlock/releases/download/v1.2.0/tlock_1.2.0_linux_amd64.tar.gz | tar -xz -C /tmp/tlock && \
    mv /tmp/tlock/tle /usr/local/bin/tle && \
    chmod +x /usr/local/bin/tle && \
    rm -rf /tmp/tlock

# Копируем код веб-интерфейса
COPY app.py .

EXPOSE 49381

CMD ["python", "app.py"]
