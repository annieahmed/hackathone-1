/**
 * Creating a sidebar enables you to:
 - create an ordered group of docs
 - render a sidebar for each doc of that group
 - provide next/previous navigation

 The sidebars can be generated from the filesystem, or explicitly defined here.

 Create as many sidebars as you want.
 */

module.exports = {
  // Manual sidebar structure for the AI-Driven Book
  bookSidebar: [
    {
      type: 'category',
      label: 'Introduction',
      collapsed: false,
      items: [
        'intro',
        'chapter-1-introduction/what-is-ai-driven-writing',
        'chapter-1-introduction/book-architecture'
      ],
    },
    {
      type: 'category',
      label: 'Chapter 1: Foundations',
      collapsed: false,
      items: [
        // Items will be added as we create them
      ],
    },
    {
      type: 'category',
      label: 'Chapter 2: AI Fundamentals',
      collapsed: true,
      items: [
        'chapter-2-ai-fundamentals/basics-of-ai',
        'chapter-2-ai-fundamentals/claude-code-technical-writing'
      ],
    },
    {
      type: 'category',
      label: 'Chapter 3: Technical Writing Principles',
      collapsed: true,
      items: [
        // Items will be added as we create them
      ],
    },
    {
      type: 'category',
      label: 'Chapter 4: Spec-Kit Plus Methodology',
      collapsed: true,
      items: [
        // Items will be added as we create them
      ],
    },
    {
      type: 'category',
      label: 'Chapter 5: RAG Systems',
      collapsed: true,
      items: [
        'chapter-5-rag-systems/introduction-to-rag'
      ],
    },
    {
      type: 'category',
      label: 'Chapter 6: Deployment & Production',
      collapsed: true,
      items: [
        // Items will be added as we create them
      ],
    },
  ],
};
