#!/bin/bash
# Finventory - Health Check Script
# Developer: Abdulaziz Alqudimi
# Company: Alqudimi Technology

set -e

echo "Checking Finventory services health..."

# Check if containers are running
echo -n "Checking containers... "
if docker-compose ps | grep -q "Up"; then
    echo "✓ Containers running"
else
    echo "✗ Containers not running"
    exit 1
fi

# Check database
echo -n "Checking database... "
if docker-compose exec -T db pg_isready -U finventory_user >/dev/null 2>&1; then
    echo "✓ Database healthy"
else
    echo "✗ Database unhealthy"
    exit 1
fi

# Check application
echo -n "Checking application... "
if curl -f http://localhost:5000/ >/dev/null 2>&1; then
    echo "✓ Application responding"
else
    echo "✗ Application not responding"
    exit 1
fi

# Check disk space
echo -n "Checking disk space... "
DISK_USAGE=$(df -h / | tail -1 | awk '{print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -lt 90 ]; then
    echo "✓ Disk usage: ${DISK_USAGE}%"
else
    echo "⚠ Disk usage high: ${DISK_USAGE}%"
fi

# Check memory
echo -n "Checking memory... "
FREE_MEM=$(free -m | grep Mem | awk '{print $7}')
if [ "$FREE_MEM" -gt 500 ]; then
    echo "✓ Free memory: ${FREE_MEM}MB"
else
    echo "⚠ Low memory: ${FREE_MEM}MB"
fi

echo ""
echo "Health check completed successfully!"
