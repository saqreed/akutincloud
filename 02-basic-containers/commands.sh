# Basic Containers

docker pull redis
docker run --name redis-1 -d redis
docker run --name redis-2 -d redis
docker run --name redis-3 -d redis
docker ps
docker stop <hash>
docker start <hash>
docker exec -it <hash> bash
