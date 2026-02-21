# Q-FRAG Frontend

React TypeScript frontend for the Quantum Fragility Simulator.

## Tech Stack

- **React 18+** with TypeScript for type safety
- **Vite** for fast development and optimized builds
- **Three.js** for WebGL-based 3D rendering
- **React Three Fiber** for declarative Three.js in React
- **@react-three/drei** for useful Three.js helpers
- **fast-check** for property-based testing
- **Vitest** for unit testing
- **CSS Modules** for component-scoped styling

## Project Structure

```
frontend/
├── src/
│   ├── components/       # React components
│   ├── services/         # API and utility services
│   ├── types/            # TypeScript type definitions
│   ├── tests/            # Test files
│   ├── App.tsx           # Main application component
│   ├── App.module.css    # App component styles
│   ├── main.tsx          # Application entry point
│   └── index.css         # Global styles
├── public/               # Static assets
├── package.json          # Dependencies and scripts
├── tsconfig.json         # TypeScript configuration (strict mode enabled)
├── vite.config.ts        # Vite configuration
└── vitest.config.ts      # Vitest test configuration
```

## Getting Started

### Prerequisites

- Node.js 18+ and npm

### Installation

```bash
npm install
```

### Development

Start the development server:

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### Building

Build for production:

```bash
npm run build
```

Preview production build:

```bash
npm run preview
```

### Testing

Run tests:

```bash
npm test
```

Run tests in watch mode:

```bash
npm run test:watch
```

### Code Quality

Format code:

```bash
npm run format
```

Lint code:

```bash
npm run lint
```

## TypeScript Configuration

The project uses TypeScript in strict mode with the following key settings:

- `strict: true` - All strict type checking options enabled
- `noUnusedLocals: true` - Report errors on unused local variables
- `noUnusedParameters: true` - Report errors on unused parameters
- `noFallthroughCasesInSwitch: true` - Report errors for fallthrough cases in switch

## CSS Modules

Component styles use CSS Modules for scoped styling. Import styles like:

```typescript
import styles from './Component.module.css';

function Component() {
  return <div className={styles.container}>...</div>;
}
```

## API Integration

The backend API is proxied through Vite during development. API calls to `/api/*` are automatically forwarded to `http://localhost:5000`.

See `src/services/api.ts` for available API functions.

## Property-Based Testing

The project uses fast-check for property-based testing. Example:

```typescript
import * as fc from 'fast-check';

it('should satisfy property', () => {
  fc.assert(
    fc.property(
      fc.double({ min: 0, max: 1, noNaN: true }),
      (value) => {
        expect(value).toBeGreaterThanOrEqual(0);
        expect(value).toBeLessThanOrEqual(1);
      }
    ),
    { numRuns: 100 }
  );
});
```

## Next Steps

The following components need to be implemented:

1. **Bloch Sphere Visualization** - Three.js/React Three Fiber component
2. **State Preparation Panel** - UI for selecting quantum states
3. **Noise Control Panel** - Sliders for noise parameters
4. **Simulation Controls** - Play/pause/reset buttons
5. **Classical Comparison Panel** - Side-by-side comparison view
6. **Educational Tooltips** - Contextual help system

See the design document in `.kiro/specs/quantum-fragility-simulator/design.md` for detailed specifications.
