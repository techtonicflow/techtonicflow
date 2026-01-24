<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechTonicFlow | Automation & AI Solutions</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #e2e8f0;
            background: #0f172a;
        }

        .hero {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 80px 20px;
            text-align: center;
        }

        .hero h1 {
            font-size: 3rem;
            margin-bottom: 10px;
            font-weight: 700;
        }

        .hero .tagline {
            font-size: 1.3rem;
            margin-bottom: 30px;
            opacity: 0.95;
        }

        .hero p {
            font-size: 1.1rem;
            max-width: 700px;
            margin: 0 auto;
            opacity: 0.9;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 20px;
        }

        .services {
            padding: 60px 20px;
            background: #1e293b;
        }

        .services h2 {
            text-align: center;
            font-size: 2.2rem;
            margin-bottom: 50px;
            color: #f1f5f9;
        }

        .service-category {
            margin-bottom: 50px;
        }

        .service-category h3 {
            color: #667eea;
            font-size: 1.8rem;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #334155;
        }

        .capabilities-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .capability-card {
            background: #0f172a;
            padding: 25px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
            transition: transform 0.2s, border-color 0.2s;
        }

        .capability-card:hover {
            transform: translateX(5px);
            border-color: #764ba2;
        }

        .capability-card h4 {
            color: #a78bfa;
            margin-bottom: 10px;
            font-size: 1.2rem;
        }

        .capability-card p {
            color: #cbd5e1;
            font-size: 0.95rem;
        }

        .capability-card ul {
            list-style: none;
            margin-top: 10px;
        }

        .capability-card li {
            color: #94a3b8;
            padding: 5px 0;
            padding-left: 20px;
            position: relative;
        }

        .capability-card li:before {
            content: "→";
            position: absolute;
            left: 0;
            color: #667eea;
        }

        .contact-section {
            padding: 60px 20px;
            background: #0f172a;
        }

        .contact-section h2 {
            text-align: center;
            font-size: 2.2rem;
            margin-bottom: 40px;
            color: #f1f5f9;
        }

        .form-container {
            max-width: 600px;
            margin: 0 auto;
            background: #1e293b;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 4px 16px rgba(0,0,0,0.3);
        }

        .form-group {
            margin-bottom: 20px;
        }

        label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #f1f5f9;
        }

        input, textarea, select {
            width: 100%;
            padding: 12px;
            border: 1px solid #334155;
            border-radius: 4px;
            font-size: 1rem;
            font-family: inherit;
            background: #0f172a;
            color: #e2e8f0;
        }

        input:focus, textarea:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }

        textarea {
            resize: vertical;
            min-height: 120px;
        }

        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 14px 40px;
            border: none;
            border-radius: 4px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            width: 100%;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
        }

        footer {
            background: #020617;
            color: #94a3b8;
            text-align: center;
            padding: 30px 20px;
        }

        footer a {
            color: #667eea;
            text-decoration: none;
        }

        footer a:hover {
            text-decoration: underline;
        }

        .success-message {
            display: none;
            background: #10b981;
            color: white;
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 20px;
            text-align: center;
        }

        @media (max-width: 768px) {
            .hero h1 {
                font-size: 2rem;
            }
            
            .hero .tagline {
                font-size: 1.1rem;
            }
            
            .form-container {
                padding: 30px 20px;
            }

            .capabilities-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <section class="hero">
        <div class="container">
            <h1>TechTonicFlow</h1>
            <p class="tagline">Automation & AI Solutions</p>
            <p>Freelance automation engineer and consultant specializing in Power Automate, Copilot Studio, UiPath, and Microsoft technologies</p>
        </div>
    </section>

    <section class="services">
        <div class="container">
            <h2>What I Can Do For You</h2>
            
            <div class="service-category">
                <h3>Microsoft Copilot Studio</h3>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <h4>Copilot Agent Development</h4>
                        <p>Build and deploy intelligent agents in production environments</p>
                        <ul>
                            <li>Custom copilots for business processes</li>
                            <li>Integration with existing Microsoft 365 workflows</li>
                            <li>Production-ready deployment and scaling</li>
                        </ul>
                    </div>
                    <div class="capability-card">
                        <h4>AI Builder Integration</h4>
                        <p>Leverage AI capabilities within your automation workflows</p>
                        <ul>
                            <li>Document processing and form recognition</li>
                            <li>Prediction models and sentiment analysis</li>
                            <li>Object detection and text classification</li>
                        </ul>
                    </div>
                </div>
            </div>

            <div class="service-category">
                <h3>Power Automate</h3>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <h4>Microsoft 365 Automation</h4>
                        <p>Streamline workflows across the Microsoft ecosystem</p>
                        <ul>
                            <li>Outlook email processing and routing</li>
                            <li>SharePoint document management workflows</li>
                            <li>OneDrive file automation</li>
                            <li>MS Planner task orchestration</li>
                            <li>OneNote content management</li>
                            <li>Excel data processing and reporting</li>
                        </ul>
                    </div>
                    <div class="capability-card">
                        <h4>Advanced Integrations</h4>
                        <p>Connect and orchestrate complex systems</p>
                        <ul>
                            <li>Azure services integration</li>
                            <li>Graph API implementations</li>
                            <li>Third-party API connections</li>
                            <li>Copilot Agent orchestration</li>
                            <li>Custom connector development</li>
                        </ul>
                    </div>
                </div>
            </div>

            <div class="service-category">
                <h3>UiPath RPA</h3>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <h4>Enterprise Automation</h4>
                        <p>Robust, scalable robotic process automation solutions</p>
                        <ul>
                            <li>REFramework implementations</li>
                            <li>Queue-based processing systems</li>
                            <li>Complex multi-step automations</li>
                            <li>Simple task automation</li>
                        </ul>
                    </div>
                    <div class="capability-card">
                        <h4>Intelligent Automation</h4>
                        <p>Advanced automation capabilities and data handling</p>
                        <ul>
                            <li>Agentic AI-powered bots</li>
                            <li>Web browser automation (Selenium, UiPath)</li>
                            <li>Data extraction and manipulation</li>
                            <li>PDF and document processing</li>
                            <li>Database operations</li>
                            <li>API integration and orchestration</li>
                        </ul>
                    </div>
                    <div class="capability-card">
                        <h4>Additional UiPath Expertise</h4>
                        <p>Comprehensive RPA development services</p>
                        <ul>
                            <li>Desktop automation</li>
                            <li>Attended and unattended robots</li>
                            <li>Error handling and logging</li>
                            <li>Process optimization and refactoring</li>
                            <li>Orchestrator configuration</li>
                            <li>Test automation</li>
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section class="contact-section" id="contact">
        <div class="container">
            <h2>Get in Touch</h2>
            <div class="form-container">
                <div class="success-message" id="successMessage">
                    Thank you! Your message has been sent successfully.
                </div>
                <form id="contactForm" action="https://formspree.io/f/mpqpboqe" method="POST">
                    <div class="form-group">
                        <label for="name">Name *</label>
                        <input type="text" id="name" name="name" required>
                    </div>
                    
                    <div class="form-group">
                        <label for="email">Email *</label>
                        <input type="email" id="email" name="email" required>
                    </div>
                    
                    <div class="form-group">
                        <label for="company">Company</label>
                        <input type="text" id="company" name="company">
                    </div>
                    
                    <div class="form-group">
                        <label for="service">Service Interested In</label>
                        <select id="service" name="service">
                            <option value="">Select a service</option>
                            <option value="copilot-studio">Copilot Studio</option>
                            <option value="power-automate">Power Automate</option>
                            <option value="uipath">UiPath</option>
                            <option value="ai-builder">AI Builder</option>
                            <option value="integration">API & Integration</option>
                            <option value="other">Other</option>
                        </select>
                    </div>
                    
                    <div class="form-group">
                        <label for="message">Message *</label>
                        <textarea id="message" name="message" required></textarea>
                    </div>
                    
                    <button type="submit">Submit Request</button>
                </form>
            </div>
        </div>
    </section>

    <footer>
        <p><strong>TechTonicFlow</strong></p>
        <p>Email: <a href="mailto:stephen@techtonicflow.onmicrosoft.com">stephen@techtonicflow.onmicrosoft.com</a></p>
        <p style="margin-top: 15px;">&copy; 2025 TechTonicFlow. All rights reserved.</p>
    </footer>

    <script>
        const form = document.getElementById('contactForm');
        const successMessage = document.getElementById('successMessage');

        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData(form);
            
            fetch(form.action, {
                method: 'POST',
                body: formData,
                headers: {
                    'Accept': 'application/json'
                }
            })
            .then(response => {
                if (response.ok) {
                    successMessage.style.display = 'block';
                    form.reset();
                    setTimeout(() => {
                        successMessage.style.display = 'none';
                    }, 5000);
                } else {
                    alert('There was a problem submitting your form. Please try again.');
                }
            })
            .catch(error => {
                alert('There was a problem submitting your form. Please try again.');
            });
        });
    </script>
</body>
</html>
