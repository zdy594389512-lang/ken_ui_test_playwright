echo "===================================== Start Playwright Test ====================================="
cd $WORKSPACE
docker run --rm -e TZ='Asia/Shanghai' --ipc=host -v $(pwd):/app -w /app -e ENV=$ENV -e NOTIFY=$NOTIFY -e RUN_MODE=$RUN_MODE zjq-playwright-image:v0.3  /bin/sh -c "python main.py"
