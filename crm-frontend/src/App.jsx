import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { updateForm } from './interactionSlice';
import axios from 'axios';
import './App.css';

function App() {
  const dispatch = useDispatch();
  // Grab the current state of the form from Redux
  const formData = useSelector((state) => state.interaction);
  
  // --- AUTH STATE ---
  const [authToken, setAuthToken] = useState(localStorage.getItem('token'));
  const [currentUser, setCurrentUser] = useState(localStorage.getItem('username'));
  const [authMode, setAuthMode] = useState('login'); // 'login' or 'register'
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');

  // --- CHAT STATE ---
  const [chatInput, setChatInput] = useState('');
  const [messages, setMessages] = useState([
    { role: 'ai', text: 'Log interaction details here (e.g., "Met Dr. Smith, discussed Prodo-X efficacy...")' }
  ]);
  const [isLoading, setIsLoading] = useState(false);

  // --- AUTHENTICATION FUNCTIONS ---
  const handleAuth = async (e) => {
    e.preventDefault();
    const endpoint = authMode === 'login' ? '/api/login' : '/api/register';
    
    try {
      const response = await axios.post(`http://127.0.0.1:8000${endpoint}`, {
        username, 
        password
      });

      if (response.data.status === "success") {
        if (authMode === 'login') {
          // Save token to browser and log in
          localStorage.setItem('token', response.data.token);
          localStorage.setItem('username', response.data.username);
          setAuthToken(response.data.token);
          setCurrentUser(response.data.username);
        } else {
          alert("Registration successful! You can now log in.");
          setAuthMode('login');
          setPassword(''); // Clear password field for login
        }
      } else {
        alert(response.data.message);
      }
    } catch (error) {
      alert("Error connecting to authentication server.");
      console.error(error);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    setAuthToken(null);
    setCurrentUser(null);
  };

  // --- CRM FUNCTIONS ---
  const handleSendMessage = async () => {
    if (!chatInput.trim()) return;

    // 1. Add user message to the chat UI
    const newMessages = [...messages, { role: 'user', text: chatInput }];
    setMessages(newMessages);
    setChatInput('');
    setIsLoading(true);

    try {
      // 2. Send the message AND the current form state to your Python server!
      const response = await axios.post('http://127.0.0.1:8000/api/chat', {
        message: chatInput,
        current_state: formData
      });

      // 3. Add the AI's text response to the chat UI
      setMessages([...newMessages, { role: 'ai', text: response.data.ai_message }]);
      
      // 4. MAGIC: Update the left-hand form with the data the AI extracted!
      dispatch(updateForm(response.data.updated_form));
      
    } catch (error) {
      console.error("Error talking to AI:", error);
      setMessages([...newMessages, { role: 'ai', text: 'Sorry, I encountered an error. Please try again.' }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSaveToDatabase = async () => {
    if (!formData.hcp_name) {
      alert("Please log an interaction with an HCP first!");
      return;
    }
    
    try {
      const response = await axios.post('http://127.0.0.1:8000/api/save', formData);
      if (response.data.status === "success") {
        alert("🎉 Successfully saved to the Cloud Database!");
      } else {
        alert("Error saving: " + response.data.message);
      }
    } catch (error) {
      console.error("Save error:", error);
      alert("Failed to connect to server.");
    }
  };


  // --- RENDER LOGIN SCREEN (If not logged in) ---
  if (!authToken) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', backgroundColor: '#f4f7f9' }}>
        <form onSubmit={handleAuth} style={{ background: 'white', padding: '40px', borderRadius: '8px', boxShadow: '0 4px 12px rgba(0,0,0,0.1)', width: '320px' }}>
          <h2 style={{ textAlign: 'center', marginBottom: '20px', color: '#1a202c' }}>
            {authMode === 'login' ? 'CRM Login' : 'Register Account'}
          </h2>
          <input 
            type="text" placeholder="Username" value={username} onChange={e => setUsername(e.target.value)}
            style={{ width: '100%', padding: '12px', marginBottom: '15px', border: '1px solid #e2e8f0', borderRadius: '6px' }} required
          />
          <input 
            type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)}
            style={{ width: '100%', padding: '12px', marginBottom: '20px', border: '1px solid #e2e8f0', borderRadius: '6px' }} required
          />
          <button type="submit" style={{ width: '100%', padding: '12px', background: '#3182ce', color: 'white', border: 'none', borderRadius: '6px', cursor: 'pointer', fontWeight: 'bold', fontSize: '16px' }}>
            {authMode === 'login' ? 'Sign In' : 'Sign Up'}
          </button>
          <p style={{ textAlign: 'center', marginTop: '15px', fontSize: '14px', cursor: 'pointer', color: '#718096' }} onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}>
            {authMode === 'login' ? "Don't have an account? Register" : 'Already have an account? Log in'}
          </p>
        </form>
      </div>
    );
  }

  // --- RENDER MAIN CRM UI (If logged in) ---
  return (
    <div className="app-container">
      {/* LEFT SIDE: The Read-Only Form */}
      <div className="form-panel">
        <h2>Log HCP Interaction</h2>
        
        <div className="form-grid">
          <div className="input-group">
            <label>HCP Name</label>
            <input type="text" value={formData.hcp_name || ''} readOnly placeholder="Search or select HCP..." />
          </div>
          
          <div className="input-group">
            <label>Interaction Type</label>
            <input type="text" value={formData.interaction_type || ''} readOnly />
          </div>
          
          <div className="input-group">
            <label>Date</label>
            <input type="text" value={formData.date || ''} readOnly placeholder="DD-MM-YYYY" />
          </div>

          <div className="input-group">
            <label>Topics Discussed</label>
            <textarea value={formData.topics_discussed || ''} readOnly placeholder="Enter key discussion points..."></textarea>
          </div>

          <div className="input-group">
            <label>Observed Sentiment</label>
            <input type="text" value={formData.sentiment || ''} readOnly placeholder="Positive, Neutral, or Negative" />
          </div>

          <div className="input-group">
            <label>Materials / Samples</label>
            <textarea 
              value={[...formData.materials_shared, ...formData.samples_distributed].join(', ')} 
              readOnly 
              placeholder="No materials added."
            ></textarea>
          </div>

          <div className="input-group">
            <label>AI Suggested Follow-ups</label>
            <ul className="follow-up-list">
              {formData.follow_up_actions.map((action, index) => (
                <li key={index}>+ {action}</li>
              ))}
            </ul>
          </div>
          
          {/* Action Buttons */}
          <div style={{ display: 'flex', gap: '10px', marginTop: '10px' }}>
            <button 
              onClick={handleSaveToDatabase}
              style={{
                flex: 1, padding: "12px", backgroundColor: "#38a169", color: "white", 
                border: "none", borderRadius: "6px", fontWeight: "bold", cursor: "pointer"
              }}
            >
              Save to Database
            </button>
            <button 
              onClick={handleLogout}
              style={{
                padding: "12px", backgroundColor: "#e53e3e", color: "white", 
                border: "none", borderRadius: "6px", fontWeight: "bold", cursor: "pointer"
              }}
            >
              Logout ({currentUser})
            </button>
          </div>
        </div>
      </div>

      {/* RIGHT SIDE: The AI Chat */}
      <div className="chat-panel">
        <div className="chat-header">
          <h3>🤖 AI Assistant</h3>
          <p>Log interaction via chat</p>
        </div>
        
        <div className="chat-history">
          {messages.map((msg, idx) => (
            <div key={idx} className={`message ${msg.role}`}>
              {msg.text}
            </div>
          ))}
          {isLoading && <div className="message ai">Thinking...</div>}
        </div>
        
        <div className="chat-input-area">
          <input 
            type="text" 
            value={chatInput} 
            onChange={(e) => setChatInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSendMessage()}
            placeholder="Describe interaction..." 
            disabled={isLoading}
          />
          <button onClick={handleSendMessage} disabled={isLoading}>Log</button>
        </div>
      </div>
    </div>
  );
}

export default App;