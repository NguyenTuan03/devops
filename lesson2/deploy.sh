#!/bin/bash

source .env

echo "Deploying application..."
echo "Environment: ${APP_ENV}"

if [[ ${APP_ENV} == "staging" ]]; then
	echo "deploying to staging"
elif [[ ${APP_ENV} == "production" ]]; then
	echo "deploying to production"
else 
	echo "Unknown env"
fi




