import React, { useEffect } from 'react';
import { Chatbot } from '../components/chatbot';

// This component wraps the entire app to add the chatbot
const ChatbotWrapper = ({ children }) => {
  // Determine backend URL based on environment
  const backendUrl = process.env.NODE_ENV === 'production' 
    ? 'https://your-backend-deployment-url.com' // Replace with actual production backend URL
    : 'http://localhost:8000';
  
  return (
    <>
      {children}
      <Chatbot backendUrl={backendUrl} />
    </>
  );
};

export default ChatbotWrapper;