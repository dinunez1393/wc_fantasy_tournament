FROM python:3.13-slim

# set work dir
WORKDIR /app

# install system deps
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# copy requirements first (cache optimization)
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# copy project
COPY . .

# collect static (IMPORTANT for your setup)
# RUN python manage.py collectstatic --noinput

# expose port
EXPOSE 8000

# run app
CMD ["gunicorn", "wc_fantasy_tournament.wsgi:application", "--bind", "0.0.0.0:8000"]


## Version: 1.1.1 -- 2026/04/24
## -- Docker tips --
# Build:  docker build -t fx3-tournament:v1.0 .
# Put a tag: docker tag fx3-tournament:v1.0 fx3-tournament:latest

# Push to dockerhub
# docker tag fx3-tournament:v1.0 yourusername/fx3-tournament:v1.0
# docker tag fx3-tournament:latest yourusername/fx3-tournament:latest
# docker login
# docker push yourusername/fx3-tournament:v1.0
# docker push yourusername/fx3-tournament:latest

# Verify build: docker images
# Delete an image: docker rmi <image_id>

# Container run command
# docker run -d \
#  --name fx3-tournament \
#  --restart unless-stopped \
#  -p 8000:8000 \
#  -v /home/dinunz1247/fx3-tournament/staticfiles:/app/staticfiles \
#  -v /home/dinunz1247/fx3-tournament/media:/app/media \
#  --env-file /home/dinunz1247/fx3-tournament/.env \
#  --add-host=host.docker.internal:host-gateway \
#  fx3-tournament:latest

# Keep collectstatic in Dockerfile + run once manually after mount
# docker exec -it fx3-tournament python manage.py collectstatic --noinput

# Running manage.py commands once the container is running
# docker exec -it <container_name> python manage.py your_command
# Example: docker exec -it fx3-tournament python manage.py migrate  -- This needs to run the first time the site is deployed


# Serving static files from the server:
# 1. create a dedicated static output directory on the VM for Nginx to serve.
     #
     #Example target:
     # /home/ubuntu_user/dirname/staticfiles
     # /home/ubuntu_user/dirname/media
    # - Make sure the dirs in the whole path have Executable access (x) -- The dirs (x) access is important, not the files themselves.
    # The access should look like this: drwxr-xr-x
    # chmod o+x /home/ubuntu_user_dir
    # - Check from linux CLI a static file:
    # curl -I https://my_website.com/static/css/base_style.css
# 2. Add static and media to the nginx config file (follow hosting_setup.txt)
# 3. Run docker image per 'docker run' command above. Then run 'docker exec' to collectatic, per command above (only if first time or there changes to static files)
# 4. Reload nginx config
