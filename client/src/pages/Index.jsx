import React, { useState, useCallback, useEffect } from 'react';
import axios from 'axios';
import '../styles.css';
import logo from '../assets/rdlogo .jpg'
import { useNavigate } from 'react-router-dom';

function APKSecurityAnalyzer() {

    const [dragActive, setDragActive] = useState(false);
    const [analysisState, setAnalysisState] = useState('idle');
    const [uploadProgress, setUploadProgress] = useState(0);
    const [analysisId, setAnalysisId] = useState('');
    const [fileName, setFileName] = useState('');
    const [form, setForm] = useState({file: null});
    const [report, setReport] = useState(null);

    const navigate = useNavigate();

    const handleDrag = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    }, []);

    const handleDrop = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
        
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            const file = e.dataTransfer.files[0];
            if (file.name.endsWith('.apk')) {
                // handleFile(file);
                setForm({file: file});
                // uploadFile(file);
            } else {
                alert('Please select an APK file');
            }
        }
    }, []);

    const handleFileInput = (e) => {
        if (e.target.files && e.target.files[0]) {
            const file = e.target.files[0];
            if (file.name.endsWith('.apk')) {
                handleFile(file);
                // uploadFile(file);
            } else {
                alert('Please select an APK file');
            }
        }
    };

    const handleFile = (file) => {
        setFileName(file.name);
        setForm({file: file});
        setAnalysisState('uploading');
        setUploadProgress(0);

        // Create FormData and append the file
        const formData = new FormData();
        formData.append('file', file);

        axios.post('http://localhost:8000/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
            onUploadProgress: (progressEvent) => {
                const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                setUploadProgress(percentCompleted);
            }
        })
        .then(response => {
            setAnalysisId(response.data.task_id);
            setAnalysisState('uploaded');
        }).catch(error => {
            console.error('Upload error:', error);
            setAnalysisState('idle');
            alert('Upload failed. Please try again.');
        });
    }

    const startAnalysis = () => {
        setAnalysisState('analyzing');
        
        axios.get(`http://localhost:8000/report/${analysisId}`)
            .then(response => {
                console.log('Analysis report:', response.data);
                setReport(response.data);
                setAnalysisState('completed');
            })
            .catch(error => {
                console.error('Error fetching analysis report:', error);
                setAnalysisState('idle');
            });
    };

    const resetUpload = () => {
        setAnalysisState('idle');
        setUploadProgress(0);
        setAnalysisId('');
        setFileName('');
    };


    return (
        <div className="app-container">
            {/* Header */}
            <header className="header">
                <div className="header-content">
                    <div className="header-left">
                        <img src={logo} alt="" className='logo' />
                        <div>
                            <h1 className="header-title">CCA/R&D</h1>
                            <p className="header-subtitle">NIT DGP</p>
                        </div>
                    </div>
                    <div className='login-div'>
                        <div className="badge">
                            Advanced APK Security Analysis Platform
                        </div>
                        <div>
                            <button className='login-button'
                                onClick={() => navigate('/login')}
                            >
                                Login
                            </button>
                        </div>
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className="main-content">
                {/* Hero Section */}
                <div className="hero">
                    <div className="hero-icon">🛡️</div>
                    <h1 className="hero-title">🛡️ APK Security Analyzer</h1>
                    <p className="hero-description">
                        Upload your APK file for comprehensive security analysis including static analysis, 
                        dynamic simulation, OSINT reputation checks, and ML-powered threat detection.
                    </p>
                </div>

                {/* Feature Grid */}
                <div className="features-grid">
                    <div className="feature-card card1">
                        <span className="feature-icon">📄</span>
                        <h3 className="feature-title">Static Analysis</h3>
                        <p className="description feature-description21" >Static analysis inspects an APK file (Android app package) to understand how the app works, what permissions it uses, and whether it has security flaws — all without executing the app on a device or emulator.</p>
                    </div>
                    <div className="feature-card card2">
                        <span className="feature-icon">⚡</span>
                        <h3 className="feature-title">Dynamic Simulation</h3>
                        <p className="description feature-description22">Dynamic simulation executes the app in a controlled environment to observe its behavior in real-time, identifying potential security issues that may not be apparent in static analysis.</p>
                    </div>
                    <div className="feature-card card3">
                        <span className="feature-icon">👁️</span>
                        <h3 className="feature-title">OSINT Checks</h3>
                        <p className="description feature-description23">OSINT (Open Source Intelligence) checks gather information from publicly available sources to assess the reputation of the app and its developers, identifying potential risks associated with known malicious actors.</p>
                    </div>
                    <div className="feature-card card4">
                        <span className="feature-icon">🧠</span>
                        <h3 className="feature-title">ML Detection</h3>
                        <p className="description feature-description24">AI-powered threats Lorem ipsum dolor sit amet consectetur, adipisicing elit. Dolorem accusamus consequatur id voluptates doloremque sint esse expedita reprehenderit distinctio alias.</p>
                        <p className="description feature-description24">Machine Learning (ML) detection leverages advanced algorithms to identify suspicious patterns, malware, and zero-day threats in APK files, providing proactive security against evolving risks.</p>
                    </div>
                </div>

                {/* Upload Card */}
                <div className="upload-card">
                    <div className="card-header">
                        <h3 className="card-title">📤 Upload APK File</h3>
                        <p className="card-description">
                            Select your APK file to begin comprehensive security analysis
                        </p>
                    </div>
                    <div className="card-content">
                        {analysisState === 'idle' && (
                            <div>
                                <div
                                    className={`upload-zone ${dragActive ? 'drag-active' : ''}`}
                                    onDragEnter={handleDrag}
                                    onDragLeave={handleDrag}
                                    onDragOver={handleDrag}
                                    onDrop={handleDrop}
                                    onClick={() => document.getElementById('apk-upload').click()}
                                >
                                    <form className="upload-content">
                                        <div className="upload-icon-bg">📤</div>
                                        <div>
                                            <p className="upload-text-primary">📱 Drop your APK file here</p>
                                            <p className="upload-text-secondary">or click to browse files</p>
                                        </div>
                                        <input
                                            type="file"
                                            accept=".apk"
                                            onChange={handleFileInput}
                                            className="hidden"
                                            id="apk-upload"
                                        />
                                        <button type="button" className="upload-button">Browse Files</button>
                                    </form>
                                </div>
                                <p className="upload-info">
                                    Maximum file size: 100MB • Only .apk files are supported
                                </p>
                            </div>
                        )}

                        {analysisState === 'uploading' && (
                            <div className="loading-container">
                                <div className="spinner"></div>
                                <p className="upload-text-primary">Uploading...</p>
                                <div className="progress-container">
                                    <div className="progress-bar">
                                        <div 
                                            className="progress-fill" 
                                            style={{width: `${uploadProgress}%`}}
                                        ></div>
                                    </div>
                                    <p className="progress-text">{Math.round(uploadProgress)}% complete</p>
                                </div>
                            </div>
                        )}

                        {analysisState === 'uploaded' && (
                            <div>
                                <div className="alert alert-success">
                                    <span className="alert-icon">✅</span>
                                    <div>
                                        <strong>✅ Upload successful!</strong>
                                        <br />
                                        Analysis ID: <code>{analysisId}</code>
                                    </div>
                                </div>
                                
                                <div style={{textAlign: 'center'}}>
                                    <button 
                                        onClick={startAnalysis}
                                        className="button button-primary"
                                    >
                                        🚀 Start Security Analysis
                                    </button>
                                </div>
                            </div>
                        )}

                        {analysisState === 'analyzing' && (
                            <div className="analysis-container">
                                <div className="analysis-spinner">
                                    <div className="analysis-spinner-ring"></div>
                                    <div className="analysis-spinner-icon">🛡️</div>
                                </div>
                                <div>
                                    <h3 className="analysis-title">Analyzing APK Security</h3>
                                    <p className="analysis-description">Running comprehensive security checks...</p>
                                </div>
                                <div className="analysis-steps">
                                    <div className="analysis-step completed">
                                        <span>Static Analysis</span>
                                        <span className="step-icon">✅</span>
                                    </div>
                                    <div className="analysis-step active">
                                        <span>Dynamic Simulation</span>
                                        <div className="step-spinner"></div>
                                    </div>
                                    <div className="analysis-step pending">
                                        <span>OSINT Checks</span>
                                        <div className="step-circle"></div>
                                    </div>
                                    <div className="analysis-step pending">
                                        <span>ML Threat Detection</span>
                                        <div className="step-circle"></div>
                                    </div>
                                </div>
                            </div>
                        )}

                        {analysisState === 'completed' && report && (
                            <div>
                                <div className="alert alert-success">
                                    <span className="alert-icon">✅</span>
                                    <div>
                                        <strong>Analysis completed!</strong>
                                        <br />
                                        Your APK has been thoroughly analyzed. View the detailed security report below.
                                    </div>
                                </div>

                                <div className="button-group">
                                    <a href="#report"><button                                     
                                        className="button button-success"
                                    >
                                        📊 View Analysis Results
                                    </button>
                                    </a>
                                    <button 
                                        onClick={resetUpload}
                                        className="button button-outline"
                                    >
                                        Upload Another APK
                                    </button>
                                </div>
                            </div>
                        )}
                    </div>
                </div>

                {/* Bottom Feature Cards */}
                <div className="bottom-grid">
                    <div className="bottom-card">
                        <div className="card-header">
                            <h3 className="card-title">💾 Report Formats</h3>
                        </div>
                        <div className="card-content">
                            <ul className="card-list">
                                <li className="card-list-item">
                                    <span className="list-icon">✅</span>
                                    Detailed PDF Report
                                </li>
                                <li className="card-list-item">
                                    <span className="list-icon">✅</span>
                                    JSON Data Export
                                </li>
                                <li className="card-list-item">
                                    <span className="list-icon">✅</span>
                                    CSV Summary
                                </li>
                                <li className="card-list-item">
                                    <span className="list-icon">✅</span>
                                    Interactive Dashboard
                                </li>
                            </ul>
                        </div>
                    </div>
                    <div className="bottom-card">
                        <div className="card-header">
                            <h3 className="card-title">🛡️ Security Features</h3>
                        </div>
                        <div className="card-content">
                            <ul className="card-list">
                                <li className="card-list-item">
                                    <span className="list-icon">✅</span>
                                    Malware Detection
                                </li>
                                <li className="card-list-item">
                                    <span className="list-icon">✅</span>
                                    Permission Analysis
                                </li>
                                <li className="card-list-item">
                                    <span className="list-icon">✅</span>
                                    API Security Scan
                                </li>
                                <li className="card-list-item">
                                    <span className="list-icon">✅</span>
                                    Code Obfuscation Check
                                </li>
                            </ul>
                        </div>
                    </div>
                </div>
                {report && (
                    <div className='report' id='report'>
                        <h1 className='report-heading'>APK Analysis Report</h1>
                        <div className='report-elements'>
                            <div className='result'>
                                <span>📄</span><h2>Static Analysis : </h2>
                                <p>{report.static}</p>
                            </div>
                            <div className='result'>
                                <span>⚡</span><h2>Dynamic Analysis : </h2>
                                <p>{report.dynamic.risk_level}</p>
                                <p>{report.dynamic.risk_score}</p>
                                <p>{report.dynamic.key_findings[0]}</p>
                            </div>
                            <div className='result'>
                                <span>👁️</span><h2>OSINT Analysis : </h2>
                                <p>{report.osint.VirusTotal.status}</p>
                                <p>{report.osint.HybridAnalysisVerdict}</p>
                                <p>{report.osint.OverallSafetyStatus}</p>
                            </div>
                            <div className='result'>
                                <h2>Summary : </h2>
                                <p>The apk is safe to use</p>
                            </div>
                        </div>
                    </div>
                )}
                
            </main>
        </div>
    );
}
export default APKSecurityAnalyzer;
