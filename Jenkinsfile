
pipeline {
    agent any

    environment {
        DOCKERHUB_NAMESPACE = 'anna55638'

        INSTRUCTORS_IMAGE = 'dance-studio-instructors'
        CATALOG_IMAGE = 'dance-studio-catalog'
        CLASSES_IMAGE = 'dance-studio-classes'
        GATEWAY_IMAGE = 'dance-studio-gateway'

        TAG = "lab3-${env.BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Images') {
            steps {
                bat 'docker build -t %INSTRUCTORS_IMAGE%:%TAG% lab3/instructors-service'
                bat 'docker build -t %CATALOG_IMAGE%:%TAG% lab3/catalog-service'
                bat 'docker build -t %CLASSES_IMAGE%:%TAG% lab3/classes-service'
                bat 'docker build -t %GATEWAY_IMAGE%:%TAG% lab3/gateway'
            }
        }

        stage('Validate Kubernetes') {
            when {
                branch 'lab3'
            }
            steps {
                bat 'kubectl config use-context docker-desktop'
                bat 'kubectl apply --dry-run=client -f lab3/k8s/postgres.yaml'
                bat 'kubectl apply --dry-run=client -f lab3/k8s/services.yaml'
                bat 'kubectl apply --dry-run=client -f lab3/k8s/gateway.yaml'
            }
        }

        stage('Push Images') {
            when {
                branch 'lab3'
            }
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKERHUB_USER',
                        passwordVariable: 'DOCKERHUB_TOKEN'
                    )
                ]) {
                    bat '''
                        @echo off
                        echo %DOCKERHUB_TOKEN%| docker login -u %DOCKERHUB_USER% --password-stdin
                        if errorlevel 1 exit /b 1
                    '''

                    bat 'docker tag %INSTRUCTORS_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%INSTRUCTORS_IMAGE%:%TAG%'
                    bat 'docker tag %CATALOG_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%CATALOG_IMAGE%:%TAG%'
                    bat 'docker tag %CLASSES_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%CLASSES_IMAGE%:%TAG%'
                    bat 'docker tag %GATEWAY_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%GATEWAY_IMAGE%:%TAG%'

                    bat 'docker push %DOCKERHUB_NAMESPACE%/%INSTRUCTORS_IMAGE%:%TAG%'
                    bat 'docker push %DOCKERHUB_NAMESPACE%/%CATALOG_IMAGE%:%TAG%'
                    bat 'docker push %DOCKERHUB_NAMESPACE%/%CLASSES_IMAGE%:%TAG%'
                    bat 'docker push %DOCKERHUB_NAMESPACE%/%GATEWAY_IMAGE%:%TAG%'

                    bat 'docker tag %INSTRUCTORS_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%INSTRUCTORS_IMAGE%:lab3'
                    bat 'docker tag %CATALOG_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%CATALOG_IMAGE%:lab3'
                    bat 'docker tag %CLASSES_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%CLASSES_IMAGE%:lab3'
                    bat 'docker tag %GATEWAY_IMAGE%:%TAG% %DOCKERHUB_NAMESPACE%/%GATEWAY_IMAGE%:lab3'

                    bat 'docker push %DOCKERHUB_NAMESPACE%/%INSTRUCTORS_IMAGE%:lab3'
                    bat 'docker push %DOCKERHUB_NAMESPACE%/%CATALOG_IMAGE%:lab3'
                    bat 'docker push %DOCKERHUB_NAMESPACE%/%CLASSES_IMAGE%:lab3'
                    bat 'docker push %DOCKERHUB_NAMESPACE%/%GATEWAY_IMAGE%:lab3'
                }
            }
        }

        stage('Deploy to Kubernetes') {
            when {
                branch 'lab3'
            }
            steps {
                bat 'kubectl apply -f lab3/k8s/postgres.yaml -n dance-studio'
                bat 'kubectl apply -f lab3/k8s/services.yaml -n dance-studio'
                bat 'kubectl apply -f lab3/k8s/gateway.yaml -n dance-studio'

                bat 'kubectl set image deployment/instructors-service instructors-service=%DOCKERHUB_NAMESPACE%/%INSTRUCTORS_IMAGE%:%TAG% -n dance-studio'
                bat 'kubectl set image deployment/catalog-service catalog-service=%DOCKERHUB_NAMESPACE%/%CATALOG_IMAGE%:%TAG% -n dance-studio'
                bat 'kubectl set image deployment/classes-service classes-service=%DOCKERHUB_NAMESPACE%/%CLASSES_IMAGE%:%TAG% -n dance-studio'
                bat 'kubectl set image deployment/gateway gateway=%DOCKERHUB_NAMESPACE%/%GATEWAY_IMAGE%:%TAG% -n dance-studio'

                bat 'kubectl rollout status deployment/instructors-service -n dance-studio --timeout=180s'
                bat 'kubectl rollout status deployment/catalog-service -n dance-studio --timeout=180s'
                bat 'kubectl rollout status deployment/classes-service -n dance-studio --timeout=180s'
                bat 'kubectl rollout status deployment/gateway -n dance-studio --timeout=180s'
            }
        }

        stage('Health Check') {
            when {
                branch 'lab3'
            }
            steps {
                bat 'kubectl get nodes'
                bat 'kubectl get deployments -n dance-studio'
                bat 'kubectl get pods -n dance-studio'
                bat 'kubectl get services -n dance-studio'

                retry(10) {
                    sleep time: 3, unit: 'SECONDS'
                    bat 'curl.exe -fsS http://localhost:30080/health'
                }

                echo 'Dance Studio Lab 3 deployed successfully!'
                echo 'Application: http://localhost:30080'
            }
        }
    }

    post {
        success {
            echo 'Lab 3 CI/CD pipeline completed successfully!'
        }

        failure {
            echo 'Lab 3 CI/CD pipeline failed!'
        }
    }
}
