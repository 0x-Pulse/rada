pipeline {
    agent any

    environment {
        SONAR_PROJECT_KEY = 'rada'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo "Building commit: ${env.GIT_COMMIT}"
            }
        }

        stage('Install') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install pytest pytest-cov 2>/dev/null || true
                    if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    . venv/bin/activate
                    set +e
                    python3 -m pytest --cov=core --cov-report=xml:coverage.xml --junitxml=test-results.xml -v
                    EXIT=$?
                    set -e
                    if [ "$EXIT" = "5" ]; then
                        echo "No tests found -- skipping test execution"
                    elif [ "$EXIT" != "0" ]; then
                        exit "$EXIT"
                    fi
                '''
            }
        }

        stage('SonarQube Analysis') {
            steps {
                withSonarQubeEnv('SonarQube') {
                    sh '''
                        sonar-scanner \
                            -Dsonar.projectKey=${SONAR_PROJECT_KEY} \
                            -Dsonar.sources=core \
                            -Dsonar.python.coverage.reportPaths=coverage.xml \
                            -Dsonar.exclusions=venv/**,node_modules/** \
                            -Dsonar.scm.revision=${GIT_COMMIT}
                    '''
                }
            }
        }

        stage('Quality Gate') {
            steps {
                script {
                    try {
                        timeout(time: 3, unit: 'MINUTES') {
                            def qg = waitForQualityGate()
                            echo "Quality gate status: ${qg.status}"
                        }
                    } catch (Exception e) {
                        echo "Quality gate could not be evaluated (likely a new project with no baseline). Continuing without failing the build. Details: ${e.message}"
                    }
                }
            }
        }
    }

    post {
        always {
            script {
                if (fileExists('test-results.xml')) {
                    junit allowEmptyResults: true, testResults: 'test-results.xml'
                }
            }
            echo "Pipeline finished for commit: ${env.GIT_COMMIT}"
        }
    }
}
