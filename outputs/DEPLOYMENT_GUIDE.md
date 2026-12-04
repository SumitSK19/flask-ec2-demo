# Flask application deployment on AWS EC2

A small Flask app packaged in Docker and deployed to an Ubuntu EC2 instance. The walkthrough below covers local development, GitHub, EC2, Docker, and Security Groups.

## 1. Run locally

Install Python 3.10+ and Docker Desktop, then from this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000> and <http://127.0.0.1:5000/health>. Stop the server with Ctrl+C.

## 2. Build and run the Docker image locally

```bash
docker build -t flask-ec2-demo:1.0 .
docker run --rm -d --name flask-ec2-demo -p 5000:5000 flask-ec2-demo:1.0
```

Open <http://localhost:5000>. Inspect with `docker ps` and `docker logs flask-ec2-demo`; stop it with `docker stop flask-ec2-demo`.

## 3. Put the code on GitHub

Create an empty repository on GitHub (do not initialize it with a README, since this folder already has one). Then run in this folder, substituting your repository URL:

```bash
git init
git add app.py requirements.txt Dockerfile .dockerignore .gitignore README.md
git commit -m "Build Flask app and Docker image"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/flask-ec2-demo.git
git push -u origin main
```

GitHub may ask you to authenticate in a browser or with a personal access token. Never commit AWS keys, SSH private keys, passwords, or `.env` files.

## 4. Launch an EC2 instance

1. Sign in to the AWS Console and open **EC2 → Instances → Launch instances**. Pick a nearby Region and name the instance `flask-ec2-demo`.
2. Choose **Ubuntu Server 24.04 LTS**, 64-bit x86 (or use a matching ARM image if you intentionally select an ARM instance type).
3. Choose a small instance type eligible under your account's current free/credit offer (for a learning demo, a burstable micro size is usually enough). Review current pricing before launch.
4. Create or select an SSH key pair. Download the private `.pem` file and keep it private; AWS cannot give it back later.
5. Under **Network settings**, create/select a security group and add these inbound rules:

   | Type | Port | Source | Purpose |
   | --- | ---: | --- | --- |
   | SSH | 22 | My IP | Admin access from your current public IP |
   | Custom TCP | 5000 | 0.0.0.0/0 | Public demo app access |

   Do not expose SSH to `0.0.0.0/0`. If using IPv6, add `::/0` only for the web port if needed. The app port is public in this learning setup; for a production deployment, put a reverse proxy/load balancer in front and use HTTPS on 443.
6. Keep a public IPv4 address enabled, review storage and estimated costs, and launch. Wait for instance state **Running** and status checks **2/2 passed**. Note its **Public IPv4 address**.

## 5. Connect and install Docker

From your computer's terminal, in the directory containing your downloaded key:

```bash
chmod 400 flask-ec2-demo.pem
ssh -i flask-ec2-demo.pem ubuntu@YOUR_EC2_PUBLIC_IP
```

Replace the key filename and IP. Ubuntu's default SSH username is `ubuntu`. Accept the host fingerprint only after confirming you connected to your instance. Once logged in, install Docker Engine using Docker's official Ubuntu apt repository:

```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources >/dev/null <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo docker run --rm hello-world
```

The commands use `sudo docker` so Docker access stays limited to administrators by default.

## 6. Deploy from GitHub

On the EC2 instance:

```bash
sudo apt install -y git
git clone https://github.com/YOUR-USERNAME/flask-ec2-demo.git
cd flask-ec2-demo
sudo docker build -t flask-ec2-demo:1.0 .
sudo docker run -d --restart unless-stopped --name flask-ec2-demo -p 5000:5000 flask-ec2-demo:1.0
```

Visit `http://YOUR_EC2_PUBLIC_IP:5000` and `http://YOUR_EC2_PUBLIC_IP:5000/health`. If you update code later, push it to GitHub, then on EC2 run:

```bash
cd ~/flask-ec2-demo
git pull
sudo docker build -t flask-ec2-demo:1.0 .
sudo docker rm -f flask-ec2-demo
sudo docker run -d --restart unless-stopped --name flask-ec2-demo -p 5000:5000 flask-ec2-demo:1.0
```

## 7. Check, troubleshoot, and clean up

```bash
sudo docker ps
sudo docker logs flask-ec2-demo
curl http://localhost:5000/health
```

If the site does not load, verify the instance is running, use its current public IP, check the container logs, and confirm the EC2 Security Group allows inbound TCP 5000. Security Group changes apply without restarting the instance. A timeout often points to network/security group configuration; a connection refused error often means the container is not listening.

When finished, stop and **terminate** the EC2 instance in the console to avoid ongoing charges. Also delete unattached EBS volumes or unused Elastic IPs if you created any. Termination is irreversible and deletes the instance's local data.

## What this project demonstrates

- A Flask application with a health endpoint.
- Docker image creation and container lifecycle commands.
- Git/GitHub source control and deployment by cloning the repository.
- EC2 Linux administration and Security Group ingress configuration.

This is a learning deployment. For a real public service, add a domain, HTTPS, a reverse proxy or load balancer, monitoring, backups, and a deliberate patching and secret-management plan.
