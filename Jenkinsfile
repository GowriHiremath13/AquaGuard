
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
