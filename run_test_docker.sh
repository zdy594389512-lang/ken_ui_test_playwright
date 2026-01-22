echo "===================================== Start Playwright Test ====================================="
cd $WORKSPACE
docker run --rm -e TZ='Asia/Shanghai' --ipc=host -v $(pwd):/app -w /app zjq-playwright-image:v0.2  /bin/sh -c "python main.py"