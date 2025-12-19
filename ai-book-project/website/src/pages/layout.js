import React from 'react';
import Layout from '@theme/Layout';
import Chatbot from '../components/chatbot/Chatbot';

export default function GlobalLayout(props) {
  const { children, ...layoutProps } = props;
  
  // Determine backend URL based on environment
  const backendUrl = process.env.NODE_ENV === 'production' 
    ? 'https://your-backend-deployment-url.com' // Replace with actual production backend URL
    : 'http://localhost:8000';
  
  return (
    <Layout {...layoutProps}>
      {children}
      <Chatbot backendUrl={backendUrl} />
    </Layout>
  );
}