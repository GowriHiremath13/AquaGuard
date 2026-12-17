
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
                echo 'Running AquaGuard automated browser tests'

                bat '''
                "C:\\Users\\Admin\\AppData\\Local\\Programs\\Python\\Python312\\python.exe" tests\\test_aquaguard.py
                '''
            }
        }
    }

    post {
        success {
            echo 'AquaGuard deployment and testing successful!'
        }

        failure {
            echo 'AquaGuard pipeline failed!'
        }
    }
}
