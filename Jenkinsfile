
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
    }

    post {
        success {
            echo 'AquaGuard deployment successful!'
        }

        failure {
            echo 'AquaGuard pipeline failed!'
        }
    }
}
