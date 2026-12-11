
pipeline {
    agent any

    environment {
        APP_IMAGE = 'dance-studio-app'
        NGINX_IMAGE = 'dance-studio-nginx'
        DOCKERHUB_NAMESPACE = 'anna55638'
        TAG = "${env.BRANCH_NAME}-${env.BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Images') {
            steps {
                bat 'docker build -t %APP_IMAGE%:%TAG% .'
                bat 'docker build -t %NGINX_IMAGE%:%TAG% nginx'
            }
        }

        stage('Tests') {
            steps {
                bat 'docker run --rm %APP_IMAGE%:%TAG% python -m pytest -v'
            }
        }

        stage('Nginx Config Test') {
            steps {
                bat 'docker run --rm --add-host app:127.0.0.1 %NGINX_IMAGE%:%TAG% nginx -t'
            }
        }

        
        stage('Push Images') {
            steps {
                withCredentials([

                    powershell '''
                        Write-Host "Docker Hub user: $env:DOCKERHUB_USER"
                        Write-Host "Token length: $($env:DOCKERHUB_TOKEN.Length)"

                        if ([string]::IsNullOrWhiteSpace($env:DOCKERHUB_TOKEN)) {
                            throw "Docker Hub token is empty!"
                        }

                        $env:DOCKERHUB_TOKEN | docker login -u $env:DOCKERHUB_USER --password-stdin

                        if ($LASTEXITCODE -ne 0) {
                            exit $LASTEXITCODE
                        }
                    '''

                    usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKERHUB_USER',
                        passwordVariable: 'DOCKERHUB_TOKEN'
                    )
                ]) {
                    powershell '''
                        $env:DOCKERHUB_TOKEN | docker login -u $env:DOCKERHUB_USER --password-stdin

                        if ($LASTEXITCODE -ne 0) {
                            exit $LASTEXITCODE
                        }
                    '''
                    bat 'docker tag %APP_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%APP_IMAGE%:%TAG%'
                    bat 'docker tag %NGINX_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%NGINX_IMAGE%:%TAG%'

                    bat 'docker push %DOCKERHUB_NAMESPACE%/%APP_IMAGE%:%TAG%'
                    bat 'docker push %DOCKERHUB_NAMESPACE%/%NGINX_IMAGE%:%TAG%'

                    script {
                        if (env.BRANCH_NAME == 'main') {
                            bat 'docker tag %APP_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%APP_IMAGE%:latest'
                            bat 'docker tag %NGINX_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%NGINX_IMAGE%:latest'

                            bat 'docker push %DOCKERHUB_NAMESPACE%/%APP_IMAGE%:latest'
                            bat 'docker push %DOCKERHUB_NAMESPACE%/%NGINX_IMAGE%:latest'
                        }
                    }

                    bat 'docker logout'
                }
            }
        }


        stage('Deploy') {
            when {
                branch 'main'
            }
            steps {
                bat 'docker tag %APP_IMAGE%:%TAG% %APP_IMAGE%:latest'
                bat 'docker tag %NGINX_IMAGE%:%TAG% %NGINX_IMAGE%:latest'

                bat 'docker compose up -d --no-build --remove-orphans'
            }
        }

        stage('Health Check') {
            when {
                branch 'main'
            }
            steps {
                retry(10) {
                    sleep time: 3, unit: 'SECONDS'
                    bat 'curl.exe -fsS http://localhost/health'
                }

                bat 'docker compose ps'
                echo 'Application deployed: http://localhost'
            }
        }
    }

    post {
        success {
            echo 'CI/CD pipeline completed successfully!'
        }

        failure {
            echo 'CI/CD pipeline failed!'
        }
    }
}
