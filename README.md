# 💧 AquaGuard – Smart Water Complaint Management System

AquaGuard is a web-based water complaint management system designed to simplify complaint registration, tracking and resolution through a centralized platform.

The project combines a Flask-based web application with DevOps practices such as Docker containerization, Jenkins CI/CD automation, Selenium testing and Slack notifications.

The goal is to make water complaint management more transparent, organized and efficient while demonstrating an automated software development and deployment workflow.

---

## 🌟 Key Features

### 1. Complaint Management
- Submit water-related complaints through the web application.
- Store complaint information in an SQLite database.
- Maintain complaint records centrally.
- Allow administrators to manage submitted complaints.

### 2. Admin Dashboard
- Secure administrator login.
- View submitted complaints.
- Update complaint statuses.
- Manage complaint resolution through a centralized dashboard.

### 3. Slack Notifications
AquaGuard integrates Slack Incoming Webhooks to provide real-time notifications.

Notifications are sent for:
- New complaint submissions.
- Complaint status updates.
- Successful Jenkins pipeline executions.
- Failed Jenkins pipeline executions.

**Slack Channels:**
- Application notifications: Configured Slack channel.
- Jenkins build notifications: `#aquaguard-builds`

### 4. Docker Containerization
- Package the Flask application into a Docker image.
- Build the image using a Dockerfile.
- Run the application inside a Docker container.
- Deploy the application on port `5000`.

### 5. Jenkins CI/CD Pipeline
A Jenkins Declarative Pipeline automates the build, deployment and testing process.

Pipeline stages:

1. **Checkout:** Fetch the latest source code from GitHub.
2. **Build Docker Image:** Build the AquaGuard Docker image.
3. **Deploy Application:** Replace the existing container and deploy the latest image.
4. **Selenium Testing:** Execute automated application tests.
5. **Post-build Notifications:** Send SUCCESS or FAILURE notifications to Slack.

### 6. Automated Testing
- Selenium is used for browser-based application testing.
- Automated tests are executed as part of the Jenkins pipeline.
- Test failures are reflected in the pipeline result.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| Containerization | Docker |
| CI/CD | Jenkins |
| Automation Testing | Selenium |
| Notifications | Slack Incoming Webhooks |
| Version Control | Git, GitHub |

---

## 🏗️ System Architecture

```text
                 USER
                   |
                   v
          AquaGuard Web Application
                   |
                   v
              Flask Backend
                   |
             +-----+------+
             |            |
             v            v
         SQLite DB    Slack Webhook
             |            |
             v            v
       Complaint      Notifications
       Management

-----------------------------------------

             DEVOPS WORKFLOW

              GitHub
                 |
                 v
               Jenkins
                 |
          Checkout Source Code
                 |
                 v
          Build Docker Image
                 |
                 v
          Deploy Container
                 |
                 v
          Selenium Testing
                 |
                 v
          Pipeline Result
                 |
                 v
          Slack Notification
```

---

## ⚙️ Project Setup

### Prerequisites

Install the following before running AquaGuard:

- Python 3.x
- Git
- Docker Desktop
- Jenkins
- Google Chrome or another supported browser
- Selenium dependencies

### 1. Clone the Repository

```bash
git clone https://github.com/GowriHiremath13/AquaGuard.git

cd AquaGuard
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Configure the required application secrets and webhook settings through your environment.

For example:

```text
AQUAGUARD_ADMIN_PASSWORD=your_secure_password
```

Configure your Slack Incoming Webhook URL using the application's expected environment variable.

**Important:** Never commit passwords, webhook URLs or other sensitive credentials to GitHub.

### 5. Run the Application

```bash
python app.py
```

Open your browser:

```text
http://localhost:5000
```

---

## 🐳 Docker Deployment

Make sure Docker Desktop is running.

### Build the Docker Image

```bash
docker build -t aquaguard:latest .
```

### Run the Container

```bash
docker run -d -p 5000:5000 --name aquaguard-app aquaguard:latest
```

### Check Running Containers

```bash
docker ps
```

### Stop the Container

```bash
docker stop aquaguard-app
```

---

## 🔄 Jenkins CI/CD Integration

AquaGuard uses a Jenkins Declarative Pipeline to automate application deployment and testing.

The Jenkins pipeline is configured to retrieve the Jenkinsfile from the GitHub repository.

### Pipeline Workflow

| Stage | Description |
|---|---|
| Checkout | Fetch source code from GitHub |
| Build Docker Image | Create the latest Docker image |
| Deploy Application | Deploy the application container |
| Selenium Testing | Run automated browser tests |
| Post Actions | Send build notifications to Slack |

### Jenkins Credentials

The Slack webhook is stored securely in Jenkins Credentials.

Credential ID:

```text
slack-webhook
```

Credential type:

```text
Secret Text
```

The Jenkinsfile retrieves this credential using Jenkins' `withCredentials` functionality.

### Build Notifications

**Successful Build:**

AquaGuard sends a SUCCESS notification to `#aquaguard-builds`, including the job name, build number and Jenkins build URL.

**Failed Build:**

AquaGuard sends a FAILURE notification to the same channel, helping identify unsuccessful pipeline executions.

---

## 🔔 GitHub Webhook Integration

GitHub webhook integration is intended to trigger Jenkins automatically whenever new changes are pushed to the repository.

Expected workflow:

```text
Developer pushes code
         |
         v
      GitHub
         |
         v
   GitHub Webhook
         |
         v
      Jenkins
         |
         v
    Build Pipeline
         |
         v
  Docker Deployment
         |
         v
   Selenium Tests
         |
         v
  Slack Notification
```

### Configuration

1. Open the GitHub repository.
2. Navigate to Settings → Webhooks.
3. Select Add webhook.
4. Enter your Jenkins webhook endpoint.
5. Select application/json as the content type.
6. Select the push event.
7. Save the webhook.
8. Verify delivery and confirm that Jenkins starts a new build after a GitHub push.

**Note:** Automatic triggering must be configured and tested separately. A successful manual Jenkins build does not establish that webhook triggering is working.

---

## 🧪 Automated Testing

AquaGuard uses Selenium for automated browser testing.

Test file:

```text
tests/test_aquaguard.py
```

The Jenkins pipeline executes the test file after deploying the application.

The test stage helps verify the application as part of the CI/CD process.

---

## 📁 Project Structure

```text
AquaGuard/
│
├── app.py
├── requirements.txt
├── Dockerfile
├── Jenkinsfile
├── README.md
│
├── templates/
│   └── HTML templates
│
├── static/
│   ├── CSS files
│   ├── JavaScript files
│   └── Images
│
└── tests/
    └── test_aquaguard.py
```

*The structure above represents the main project organization; retain any additional files and folders present in the repository.*

---

## 🔐 Security Considerations

- Store administrator passwords securely.
- Keep Slack webhook URLs out of source code.
- Use Jenkins Credentials for sensitive pipeline values.
- Avoid committing environment files containing secrets.
- Restrict access to administrative functionality.
- Use appropriate access controls when deploying the application.

---

## 🎯 Project Objectives

1. Simplify water complaint registration and management.
2. Provide centralized complaint tracking.
3. Improve communication through Slack notifications.
4. Demonstrate Docker-based application containerization.
5. Implement automated CI/CD using Jenkins.
6. Integrate Selenium-based automated testing.
7. Explore automated deployment triggered by GitHub changes.

---

## 🚀 Future Enhancements

- Automatic GitHub-to-Jenkins build triggering.
- Application health checks and deployment verification.
- Enhanced monitoring and logging.
- More comprehensive automated test coverage.
- Role-based administrator access.
- Analytics and complaint-resolution reports.

---

## 👩‍💻 Project Information

**Project Name:** AquaGuard

**Category:** DevOps / Web Application

**Backend:** Python Flask

**CI/CD:** Jenkins

**Containerization:** Docker

**Testing:** Selenium

**Notifications:** Slack

**Version Control:** GitHub

**Repository:** https://github.com/GowriHiremath13/AquaGuard

---

*Built as a practical project demonstrating the integration of web development, containerization, continuous integration, automated testing and notification systems.*
