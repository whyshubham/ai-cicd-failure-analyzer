pipeline {
    agent any

    environment {
        IMAGE_NAME = 'whyshubham/ai-cicd-failure-analyzer'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build & Test (Maven + JaCoCo)') {
            steps {
                sh '''#!/usr/bin/env bash
                    set -o pipefail
                    mvn -B clean verify 2>&1 | tee build.log
                '''
            }
        }

        stage('SonarQube Scan') {
            steps {
                withCredentials([string(credentialsId: 'sonar-token', variable: 'SONAR_TOKEN')]) {
                    sh '''#!/usr/bin/env bash
                        set -o pipefail
                        mvn -B sonar:sonar \
                            -Dsonar.token="$SONAR_TOKEN" \
                            -Dsonar.host.url="${SONAR_HOST_URL:-https://sonarcloud.io}" 2>&1 | tee -a build.log
                    '''
                }
            }
        }

        stage('Docker Build') {
            steps {
                sh '''#!/usr/bin/env bash
                    set -o pipefail
                    docker build -t "${IMAGE_NAME}:${BUILD_NUMBER}" . 2>&1 | tee -a build.log
                '''
            }
        }
    }

    post {
        failure {
            withCredentials([string(credentialsId: 'gemini-api-key', variable: 'GEMINI_API_KEY')]) {
                sh 'python3 scripts/analyze_log.py build.log'
            }
        }
    }
}
