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
        'chapter-3-technical-writing/introduction-to-technical-writing'
      ],
    },
    {
      type: 'category',
      label: 'Chapter 4: Spec-Kit Plus Methodology',
      collapsed: true,
      items: [
        'chapter-4-spec-kit-plus/introduction-to-spec-kit-plus'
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
        'chapter-6-deployment/introduction-to-deployment'
      ],
    },
    {
      type: 'category',
      label: 'Module 1: The Robotic Nervous System (ROS 2)',
      collapsed: true,
      items: [
        {
          type: 'category',
          label: 'Chapter 1: ROS 2 Fundamentals',
          collapsed: false,
          items: [
            'module1/chapter1-intro',
            'module1/nodes-concept',
            'module1/topics-concept',
            'module1/services-concept',
            'module1/actions-concept',
            'module1/chapter1-summary'
          ],
        },
        {
          type: 'category',
          label: 'Chapter 2: Practical Implementation with rclpy and URDF',
          collapsed: false,
          items: [
            'module1/chapter2-intro',
            'module1/rclpy-fundamentals',
            'module1/custom-messages',
            'module1/urdf-fundamentals',
            'module1/chapter2-summary'
          ],
        },
        {
          type: 'category',
          label: 'Chapter 3: Bridging AI Agents to Robot Control',
          collapsed: false,
          items: [
            'module1/chapter3-intro',
            'module1/ai-ros-integration',
            'module1/sensor-data-flow',
            'module1/control-command-flow',
            'module1/chapter3-summary'
          ],
        }
      ],
    },
    {
      type: 'category',
      label: 'Module 2: The Digital Twin (Gazebo & Unity)',
      collapsed: true,
      items: [
        {
          type: 'category',
          label: 'Chapter 1: Digital Twin Fundamentals',
          collapsed: false,
          items: [
            'module2/chapter1-intro',
            'module2/physics-fundamentals',
            'module2/gravity-concepts',
            'module2/collision-detection',
            'module2/environment-modeling',
            'module2/chapter1-summary'
          ],
        },
        {
          type: 'category',
          label: 'Chapter 2: Gazebo Simulation & World Building',
          collapsed: false,
          items: [
            'module2/chapter2-intro',
            'module2/gazebo-world-building',
            'module2/urdf-import-configuration',
            'module2/physics-parameters',
            'module2/sensor-configuration',
            'module2/chapter2-summary'
          ],
        },
        {
          type: 'category',
          label: 'Chapter 3: Unity Integration & Advanced Simulation',
          collapsed: false,
          items: [
            'module2/chapter3-intro',
            'module2/sensor-simulation-unity',
            'module2/ros-integration',
            'module2/complete-simulation-scenarios',
            'module2/hybrid-simulation-workflows',
            'module2/chapter3-summary'
          ],
        }
      ],
    },
    {
      type: 'category',
      label: 'Module 3: AI-Powered Simulation (Isaac Sim & Synthetic Data)',
      collapsed: true,
      items: [
        {
          type: 'category',
          label: 'Chapter 1: Isaac Sim Fundamentals & Physics',
          collapsed: false,
          items: [
            'module3/chapter1-intro',
            'module3/isaac-sim-physics',
            'module3/sensor-simulation-isaac',
            'module3/chapter1-summary'
          ],
        },
        {
          type: 'category',
          label: 'Chapter 2: Perception & Navigation in Isaac Sim',
          collapsed: false,
          items: [
            'module3/chapter2-intro',
            'module3/perception-navigation'
          ],
        },
        {
          type: 'category',
          label: 'Chapter 3: Isaac Sim Integration & Deployment',
          collapsed: false,
          items: [
            'module3/isaac-sim-integration',
            'module3/ai-brain-integration',
            'module3/synthetic-data-generation',
            'module3/chapter3-summary'
          ],
        }
      ],
    },
    {
      type: 'category',
      label: 'Module 4: Vision-Language-Action (VLA) Systems',
      collapsed: true,
      items: [
        {
          type: 'category',
          label: 'Chapter 1: Vision-Language Integration',
          collapsed: false,
          items: [
            'module4/chapter1-intro',
            'module4/speech-recognition-fundamentals',
            'module4/visual-understanding-concepts',
            'module4/multimodal-ai-concepts',
            'module4/audio-input-handling',
            'module4/chapter1-exercises',
            'module4/chapter1-code-examples',
            'module4/chapter1-summary'
          ],
        },
        {
          type: 'category',
          label: 'Chapter 2: Planning & Action Execution',
          collapsed: false,
          items: [
            'module4/chapter2-intro',
            'module4/llm-planning-concepts',
            'module4/ros2-action-execution',
            'module4/command-mapping-concepts',
            'module4/chapter2-exercises',
            'module4/chapter2-code-examples',
            'module4/chapter2-summary'
          ],
        },
        {
          type: 'category',
          label: 'Chapter 3: End-to-End VLA Systems',
          collapsed: false,
          items: [
            'module4/chapter3-intro',
            'module4/vla-architecture-concepts',
            'module4/error-handling-recovery',
            'module4/safety-validation-layer',
            'module4/chapter3-exercises',
            'module4/chapter3-code-examples',
            'module4/chapter3-summary'
          ],
        },
        'module4/module4-summary',
        'module4/validation-review'
      ],
    },
  ],
};
