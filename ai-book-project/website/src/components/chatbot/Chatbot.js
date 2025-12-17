import React, { useState, useRef, useEffect } from 'react';
import './Chatbot.css';

const Chatbot = ({ backendUrl = 'http://localhost:8000' }) => {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const userMessage = { id: Date.now(), text: inputValue, sender: 'user' };
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await fetch(`${backendUrl}/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: inputValue,
          top_k: 5,
          threshold: 0.7
        }),
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      const data = await response.json();
      
      const botMessage = {
        id: Date.now() + 1,
        text: data.answer,
        sender: 'bot',
        sources: data.sources || []
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error getting response:', error);
      
      const errorMessage = {
        id: Date.now() + 1,
        text: "Sorry, I encountered an error. Please try again.",
        sender: 'bot',
        isError: true
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const toggleChat = () => {
    setIsChatOpen(!isChatOpen);
  };

  const startNewChat = () => {
    setMessages([]);
  };

  return (
    <div className="chatbot-container">
      {isChatOpen ? (
        <div className="chatbot">
          <div className="chatbot-header">
            <div className="chatbot-title">AI Book Assistant</div>
            <div className="chatbot-controls">
              <button onClick={startNewChat} className="new-chat-btn">New Chat</button>
              <button onClick={toggleChat} className="close-btn">−</button>
            </div>
          </div>
          
          <div className="chatbot-messages">
            {messages.length === 0 ? (
              <div className="welcome-message">
                <h3>Welcome to the AI Book Assistant!</h3>
                <p>Ask me anything about the content in this book. I can help explain concepts, find specific information, or summarize topics.</p>
              </div>
            ) : (
              messages.map((message) => (
                <div 
                  key={message.id} 
                  className={`message ${message.sender === 'user' ? 'user-message' : 'bot-message'}`}
                >
                  <div className="message-content">
                    {message.sender === 'bot' ? (
                      <>
                        <div className="bot-text">{message.text}</div>
                        {message.sources && message.sources.length > 0 && (
                          <details className="sources-details">
                            <summary>Sources</summary>
                            <ul className="sources-list">
                              {message.sources.map((source, index) => (
                                <li key={index} className="source-item">
                                  <div className="source-content">{source.content.substring(0, 100)}{source.content.length > 100 ? '...' : ''}</div>
                                  <div className="source-score">Score: {(source.score * 100).toFixed(2)}%</div>
                                </li>
                              ))}
                            </ul>
                          </details>
                        )}
                        {message.isError && (
                          <div className="error-message">
                            Note: There was an issue processing your request. Please try again.
                          </div>
                        )}
                      </>
                    ) : (
                      <div className="user-text">{message.text}</div>
                    )}
                  </div>
                </div>
              ))
            )}
            {isLoading && (
              <div className="message bot-message">
                <div className="message-content">
                  <div className="typing-indicator">
                    <div className="dot"></div>
                    <div className="dot"></div>
                    <div className="dot"></div>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
          
          <form onSubmit={handleSubmit} className="chatbot-input-form">
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask about the book content..."
              disabled={isLoading}
              className="chatbot-input"
              rows="1"
            />
            <button 
              type="submit" 
              disabled={!inputValue.trim() || isLoading}
              className="chatbot-send-btn"
            >
              Send
            </button>
          </form>
        </div>
      ) : (
        <button onClick={toggleChat} className="chatbot-launcher">
          💬 AI Assistant
        </button>
      )}
    </div>
  );
};

export default Chatbot;