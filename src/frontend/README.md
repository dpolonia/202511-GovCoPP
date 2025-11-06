# Frontend Application

This directory contains the frontend application code.

## Structure

```
frontend/
├── components/       # Reusable UI components
├── pages/            # Page components/views
├── services/         # API clients and services
├── store/            # State management (Redux/Vuex/etc)
├── hooks/            # Custom React hooks
├── utils/            # Utility functions
├── styles/           # Global styles and themes
└── types/            # TypeScript type definitions
```

## Getting Started

### Install Dependencies

```bash
npm install
# or
yarn install
```

### Run Development Server

```bash
npm run dev
# or
yarn dev
```

The application will be available at `http://localhost:3000`

### Build for Production

```bash
npm run build
# or
yarn build
```

## Technology Stack

- **Framework:** React/Vue/Angular (to be determined)
- **State Management:** Redux/Vuex/NgRx
- **Styling:** CSS Modules/Styled Components/Tailwind CSS
- **Build Tool:** Webpack/Vite
- **Testing:** Jest + React Testing Library

## Component Guidelines

### Component Structure

```typescript
// Button.tsx
import React from 'react';
import styles from './Button.module.css';

interface ButtonProps {
  label: string;
  onClick: () => void;
  variant?: 'primary' | 'secondary';
  disabled?: boolean;
}

export const Button: React.FC<ButtonProps> = ({
  label,
  onClick,
  variant = 'primary',
  disabled = false
}) => {
  return (
    <button
      className={`${styles.button} ${styles[variant]}`}
      onClick={onClick}
      disabled={disabled}
    >
      {label}
    </button>
  );
};
```

### Component Testing

```typescript
// Button.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from './Button';

describe('Button', () => {
  it('renders with label', () => {
    render(<Button label="Click me" onClick={() => {}} />);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });

  it('calls onClick when clicked', () => {
    const handleClick = jest.fn();
    render(<Button label="Click me" onClick={handleClick} />);
    fireEvent.click(screen.getByText('Click me'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
});
```

## State Management

Use centralized state management for:
- User authentication state
- Global UI state (modals, notifications)
- Shared data across multiple components
- Complex state logic

Use local state for:
- Form inputs
- UI toggles
- Component-specific state

## Styling Guidelines

- Use CSS Modules or styled-components for component-level styles
- Use a consistent naming convention (BEM recommended)
- Create reusable design tokens (colors, spacing, typography)
- Ensure responsive design for mobile devices
- Follow accessibility guidelines (WCAG 2.1)

## API Integration

```typescript
// services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL,
  timeout: 10000,
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const userService = {
  getUsers: () => api.get('/users'),
  getUser: (id: number) => api.get(`/users/${id}`),
  createUser: (data: any) => api.post('/users', data),
  updateUser: (id: number, data: any) => api.patch(`/users/${id}`, data),
  deleteUser: (id: number) => api.delete(`/users/${id}`),
};
```

## Testing

Run tests:
```bash
npm test
```

Run tests with coverage:
```bash
npm run test:coverage
```

## Accessibility

- Use semantic HTML elements
- Include ARIA labels where appropriate
- Ensure keyboard navigation works
- Maintain sufficient color contrast
- Test with screen readers
- Support keyboard-only navigation

## Performance

- Lazy load components and routes
- Optimize images and assets
- Use code splitting
- Implement virtual scrolling for long lists
- Minimize bundle size
- Use React.memo/useMemo for expensive computations

## Contributing

See [CONTRIBUTING.md](../../CONTRIBUTING.md) for guidelines.
