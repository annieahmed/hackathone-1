import React from 'react';
import OriginalLayout from '@theme-original/Layout';
import Chatbot from '../components/chatbot/Chatbot';

export default function Layout(props) {
  // Determine backend URL based on environment
  const backendUrl = process.env.NODE_ENV === 'production' 
    ? 'https://your-backend-deployment-url.com' // Replace with actual production backend URL
    : 'http://localhost:8000';
  
  return (
    <>
      <OriginalLayout {...props}>
        {props.children}
      </OriginalLayout>
      <Chatbot backendUrl={backendUrl} />
    </>
  );
}