# CopilotKit AG-UI Integration Guide

## Overview
CopilotKit has been successfully integrated into the DealWitIt application, providing AI-powered chat capabilities for users.

## What Was Installed

### Packages Added
- `@copilotkit/react-ui` - Pre-built UI components for CopilotKit
- `@copilotkit/react-core` - Core React hooks and functionality
- `@copilotkit/runtime` - Runtime for managing frontend-backend communication

## Implementation Details

### 1. API Route (`web/src/app/api/copilotkit/route.ts`)
Created a Next.js API route that handles communication between the frontend and CopilotKit runtime:
- Endpoint: `/api/copilotkit`
- Uses `OpenAIAdapter` for AI capabilities
- Configured with `copilotRuntimeNextJSAppRouterEndpoint`

### 2. Root Layout (`web/src/app/layout.tsx`)
Wrapped the entire application with the `CopilotKit` provider:
- **License Key**: `ck_pub_a21c9b4bd5dbd3edd0c9e4edbded8100`
- **Runtime URL**: `/api/copilotkit`
- Imported CopilotKit styles: `@copilotkit/react-ui/styles.css`

### 3. Authenticated Layout (`web/src/app/(pages)/(authed)/layout.tsx`)
Added `<CopilotPopup />` component:
- Renders a floating chat icon in the bottom-right corner
- Available on all authenticated pages (dashboard, reports, settings, etc.)
- Opens an AI chat window when clicked

## Features

### AI Chat Interface
- **Location**: Floating icon on all authenticated pages
- **Functionality**: 
  - Users can ask questions about their reports
  - Get help with cultural due diligence analysis
  - Receive AI-powered insights

### Integration Points
The CopilotKit chat is available throughout the authenticated experience:
- Dashboard
- Reports listing page
- Individual report view
- Settings
- Team management
- Support

## How to Use

### For Users
1. Log in to the DealWitIt platform
2. Look for the floating chat icon in the bottom-right corner
3. Click the icon to open the AI assistant
4. Ask questions or request help with your cultural due diligence tasks

### For Developers

#### Extending CopilotKit
You can enhance the integration by:

1. **Adding Custom Actions**:
```typescript
import { useCopilotAction } from "@copilotkit/react-core";

useCopilotAction({
  name: "analyzeCulturalFit",
  description: "Analyze cultural fit between two companies",
  parameters: [
    {
      name: "acquirer",
      type: "string",
      description: "The acquiring company name",
    },
    {
      name: "target",
      type: "string",
      description: "The target company name",
    },
  ],
  handler: async ({ acquirer, target }) => {
    // Your custom logic here
  },
});
```

2. **Adding Context**:
```typescript
import { useCopilotReadable } from "@copilotkit/react-core";

useCopilotReadable({
  description: "Current report data",
  value: reportData,
});
```

3. **Customizing the UI**:
Modify the CopilotPopup props in `web/src/app/(pages)/(authed)/layout.tsx`:
```typescript
<CopilotPopup
  labels={{
    title: "DealWitIt AI Assistant",
    initial: "Hi! How can I help you with your cultural due diligence analysis?",
  }}
/>
```

## Configuration

### Environment Variables
No additional environment variables are required for basic functionality. The license key is embedded in the code.

### OpenAI Integration
The current setup uses `OpenAIAdapter`. To configure with your own OpenAI API key, you would need to:
1. Set `OPENAI_API_KEY` environment variable
2. Pass it to the OpenAIAdapter in `web/src/app/api/copilotkit/route.ts`

## Testing

### Build Verification
Run the following to verify the integration:
```bash
cd web
npm run build
```

### Development Testing
1. Start the development server:
```bash
npm run dev
```

2. Navigate to any authenticated page
3. Look for the floating chat icon
4. Click and interact with the AI assistant

## Troubleshooting

### Common Issues

1. **Chat icon not appearing**:
   - Ensure you're on an authenticated page
   - Check browser console for errors
   - Verify CopilotKit provider is properly wrapped in layout.tsx

2. **API errors**:
   - Check `/api/copilotkit` endpoint is accessible
   - Verify license key is valid
   - Ensure OpenAI adapter is configured correctly

3. **Build errors**:
   - Run `npm install` to ensure all dependencies are installed
   - Check for TypeScript errors with `npm run build`

## Next Steps

### Recommended Enhancements
1. **Custom Actions**: Add domain-specific actions for report generation and analysis
2. **Context Awareness**: Make the assistant aware of current report data
3. **Custom Styling**: Match the chat UI to DealWitIt's brand colors
4. **Backend Integration**: Connect to your existing report generation APIs

### Resources
- [CopilotKit Documentation](https://docs.copilotkit.ai)
- [CopilotKit GitHub](https://github.com/CopilotKit/CopilotKit)
- [Next.js App Router Integration](https://docs.copilotkit.ai/integrations/next-js)

## Summary
CopilotKit has been successfully integrated into DealWitIt with:
- ✅ License key configured
- ✅ API route created
- ✅ Provider setup in root layout
- ✅ Chat popup available on authenticated pages
- ✅ Build verification passed

The AI assistant is now ready to help users with their cultural due diligence analysis!
