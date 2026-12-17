
pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                echo 'Fetching AquaGuard source code'
                checkout scm
            }
        }

        stage('Build Docker Image') {
            steps {
                echo 'Building AquaGuard Docker image'
                bat 'docker build -t aquaguard:latest .'
            }
        }

        stage('Deploy Application') {
            steps {
                echo 'Deploying AquaGuard container'

                bat '''
                docker rm -f aquaguard-app 2>NUL
                docker run -d -p 5000:5000 --name aquaguard-app aquaguard:latest
                '''
            }
        }

        stage('Selenium Testing') {
            steps {
                echo 'Running AquaGuard automated tests'

                bat '''
                "C:\\Users\\Admin\\AppData\\Local\\Programs\\Python\\Python312\\python.exe" tests\\test_aquaguard.py
                '''
            }
        }
    }

    post {
        success {
            withCredentials([string(credentialsId: 'slack-webhook', variable: 'SLACK_WEBHOOK')]) {
                powershell '''
                    $payload = @{
                        text = "SUCCESS: AquaGuard CI/CD pipeline completed! Docker deployment and Selenium tests passed."
                    } | ConvertTo-Json

                    Invoke-RestMethod -Uri $env:SLACK_WEBHOOK -Method Post -ContentType "application/json" -Body $payload
                '''
            }
        }

        failure {
            withCredentials([string(credentialsId: 'slack-webhook', variable: 'SLACK_WEBHOOK')]) {
                powershell '''
                    $payload = @{
                        text = "FAILED: AquaGuard CI/CD pipeline failed. Check Jenkins Console Output."
                    } | ConvertTo-Json

                    Invoke-RestMethod -Uri $env:SLACK_WEBHOOK -Method Post -ContentType "application/json" -Body $payload
                '''
            }
        }
    }
}
