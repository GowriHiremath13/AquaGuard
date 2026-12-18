```groovy
pipeline {
    agent any

    stages {

        // 1. BUILD DOCKER IMAGE
        stage('Build Docker Image') {
            steps {
                echo 'Building AquaGuard Docker image'
                bat 'docker build -t aquaguard:latest .'
            }
        }

        // 2. DEPLOY APPLICATION
        stage('Deploy Application') {
            steps {
                withCredentials([
                    string(credentialsId: 'aquaguard-admin-password', variable: 'ADMIN_PASSWORD'),
                    string(credentialsId: 'slack-webhook', variable: 'SLACK_WEBHOOK')
                ]) {
                    bat '''
                        docker rm -f aquaguard-app 2>NUL
                        docker run -d -p 5000:5000 --name aquaguard-app -v aquaguard-data:/app/database -e AQUAGUARD_ADMIN_PASSWORD=%ADMIN_PASSWORD% -e SLACK_WEBHOOK_URL=%SLACK_WEBHOOK% aquaguard:latest
                    '''
                }
            }
        }

        // 3. SELENIUM TESTING
        stage('Selenium Testing') {
            steps {
                echo 'Running AquaGuard automated tests'

                bat '''
                    "C:\\Users\\Admin\\AppData\\Local\\Programs\\Python\\Python312\\python.exe" tests\\test_aquaguard.py
                '''
            }
        }
    }

    // 4. SLACK BUILD NOTIFICATIONS
    post {
        success {
            withCredentials([string(credentialsId: 'slack-webhook', variable: 'SLACK_WEBHOOK')]) {
                powershell '''
                    $payload = @{
                        text = "GREEN: AquaGuard BUILD SUCCESS! Job: $env:JOB_NAME | Build: #$env:BUILD_NUMBER | Docker deployment and Selenium tests passed. Details: $env:BUILD_URL"
                    } | ConvertTo-Json

                    Invoke-RestMethod -Uri $env:SLACK_WEBHOOK -Method Post -ContentType "application/json" -Body $payload
                '''
            }
        }

        failure {
            withCredentials([string(credentialsId: 'slack-webhook', variable: 'SLACK_WEBHOOK')]) {
                powershell '''
                    $payload = @{
                        text = "RED: AquaGuard BUILD FAILED! Job: $env:JOB_NAME | Build: #$env:BUILD_NUMBER | Check Jenkins Console Output. Details: $env:BUILD_URL"
                    } | ConvertTo-Json

                    Invoke-RestMethod -Uri $env:SLACK_WEBHOOK -Method Post -ContentType "application/json" -Body $payload
                '''
            }
        }
    }
}
```