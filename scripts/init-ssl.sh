#!/bin/bash
# Finventory - SSL Certificate Initialization Script
# Developer: Abdulaziz Alqudimi
# Company: Alqudimi Technology

set -e

# Check if domain is provided
if [ -z "$1" ]; then
    echo "Usage: ./init-ssl.sh yourdomain.com"
    exit 1
fi

DOMAIN=$1
EMAIL=${2:-eng7mi@gmail.com}

echo "Initializing SSL certificate for ${DOMAIN}..."

# Create directories
mkdir -p nginx/certbot nginx/ssl

# Get certificate using certbot
docker run -it --rm \
    -v $(pwd)/nginx/ssl:/etc/letsencrypt \
    -v $(pwd)/nginx/certbot:/var/www/certbot \
    certbot/certbot certonly --webroot \
    --webroot-path=/var/www/certbot \
    -d ${DOMAIN} \
    --email ${EMAIL} \
    --agree-tos \
    --no-eff-email

echo "SSL certificate obtained successfully!"
echo "Certificate stored in: nginx/ssl/"
echo ""
echo "Next steps:"
echo "1. Uncomment HTTPS server block in nginx/conf.d/finventory.conf"
echo "2. Update server_name in the configuration"
echo "3. Restart Nginx: docker-compose restart nginx"
