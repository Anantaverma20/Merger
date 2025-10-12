# CopilotKit Backend Integration Guide

## Overview
CopilotKit has been successfully integrated with the DealWitIt backend API, providing AI-powered assistance with direct access to your report data and analysis tools.

## What's Been Implemented

### 1. Backend Actions in CopilotKit Route (`web/src/app/api/copilotkit/route.ts`)

Four custom actions have been added that connect directly to your backend API:

#### `list_reports`
- **Description**: Gets a list of all completed reports in the system
- **Parameters**: None
- **Returns**: Report summaries including IDs, titles, companies, compatibility scores, and creation dates
- **Usage**: "Show me all my reports" or "What reports do I have?"

#### `get_report_details`
- **Description**: Gets detailed information about a specific report by its ID
- **Parameters**: `report_id` (string) - UUID of the report
- **Returns**: Full analysis including cultural compatibility score, strategic summary, culture clashes, and growth opportunities
- **Usage**: "Tell me about report [ID]" or "Show me the details of the latest report"

#### `analyze_cultural_compatibility`
- **Description**: Gets insights about cultural compatibility between two companies from existing reports
- **Parameters**: 
  - `acquirer` (string) - Name of the acquiring company
  - `target` (string) - Name of the target company
- **Returns**: Compatibility analysis if report exists, or message suggesting to create new report
- **Usage**: "What's the compatibility between Apple and Tesla?" or "Analyze Microsoft acquiring LinkedIn"

#### `get_report_summary`
- **Description**: Gets a concise summary of a report's key findings
- **Parameters**: `report_id` (string) - UUID of the report
- **Returns**: Quick overview with scores, clash count, growth opportunities, and key insight
- **Usage**: "Give me a summary of report [ID]" or "Summarize the latest report"

### 2. Context-Aware Components

#### Reports List Page (`web/src/app/(pages)/(authed)/dashboard/reports/page.tsx`)
- Uses `useCopilotReadable` to provide context about all reports currently loaded
- The AI assistant knows what reports are visible on the page
- Can answer questions like "Which report has the highest compatibility score?" or "Show me reports created this month"

#### Individual Report Page (`web/src/app/(pages)/(authed)/dashboard/reports/[id]/page.tsx`)
- Uses `useCopilotReadable` to provide detailed context about the current report
- The AI assistant has access to all report details, scores, clashes, and opportunities
- Can answer questions like "What are the main culture clashes?" or "Explain this compatibility score"

## How to Use

### For End Users

1. **Navigate to any authenticated page** - The CopilotKit chat icon appears in the bottom-right corner

2. **Ask questions about your reports**:
   - "Show me all my reports"
   - "What's my highest scoring report?"
   - "Tell me about the Apple and Tesla analysis"
   - "What are the culture clashes in this report?"
   - "Summarize the latest acquisition analysis"

3. **Get intelligent responses** - The AI assistant will:
   - Use the backend actions to fetch real data
   - Understand the context of the page you're on
   - Provide specific, data-driven answers

### Example Conversations

**On the Reports List Page:**
```
User: "What reports do I have?"
AI: [Calls list_reports action and shows all reports with scores and dates]

User: "Which one has the best compatibility score?"
AI: [Analyzes the reports context and identifies the highest scoring report]
```

**On a Report Detail Page:**
```
User: "What are the main concerns with this acquisition?"
AI: [Uses the report context to highlight top culture clashes]

User: "What opportunities exist?"
AI: [Lists the growth opportunities from the current report]
```

**General Questions:**
```
User: "How compatible are Microsoft and LinkedIn?"
AI: [Calls analyze_cultural_compatibility and returns existing analysis or suggests creating new report]
```

## Technical Architecture

### Data Flow

```
User Question → CopilotKit AI → Backend Actions → FastAPI Backend → Database
                     ↓                                      ↓
              Context (useCopilotReadable) ←───────── Response Data
```

### Key Components

1. **CopilotKit Runtime** (`/api/copilotkit`)
   - Manages AI conversations
   - Routes tool calls to action handlers
   - Uses OpenAI adapter for language understanding

2. **Action Handlers**
   - JavaScript functions that call your FastAPI backend
   - Transform backend responses into AI-friendly formats
   - Handle errors gracefully

3. **Context Providers** (`useCopilotReadable`)
   - Make page data available to the AI
   - Update automatically when data changes
   - Provide semantic descriptions of data

## Environment Configuration

The integration uses the following environment variable:

```bash
# web/.env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
```

This URL is used by the CopilotKit actions to communicate with your FastAPI backend.

## Testing the Integration

### 1. Start the Application

```bash
./run.sh
```

This starts both the backend (port 8000) and frontend (port 3000).

### 2. Navigate to the Dashboard

Go to `http://localhost:3000/dashboard` and log in if needed.

### 3. Open the CopilotKit Chat

Click the chat icon in the bottom-right corner.

### 4. Try These Test Queries

- "Show me all my reports"
- "What's the latest report about?"
- "List all reports with scores above 70"
- "What are the culture clashes in this report?" (on a report detail page)

## Benefits of This Integration

### 1. **Direct Backend Access**
- No need for a separate MCP server
- Actions call your existing FastAPI endpoints
- Real-time data from your database

### 2. **Context Awareness**
- AI knows what page the user is on
- Automatically aware of current report data
- Can reference visible information

### 3. **Type Safety**
- TypeScript definitions for all actions
- Parameter validation
- Error handling

### 4. **Extensible**
- Easy to add new actions
- Can integrate with any backend endpoint
- Flexible response formats

## Adding New Actions

To add a new action that connects to your backend:

1. **Add the action definition** in `web/src/app/api/copilotkit/route.ts`:

```typescript
{
  name: "your_action_name",
  description: "Clear description for the AI",
  parameters: [
    {
      name: "param_name",
      type: "string",
      description: "Parameter description",
      required: true,
    },
  ],
  handler: async (args: any) => {
    const { param_name } = args;
    try {
      const response = await fetch(`${BACKEND_URL}/api/v1/your-endpoint/${param_name}`);
      if (!response.ok) {
        return { error: "Error message" };
      }
      const data = await response.json();
      return { 
        // Transform data for AI consumption
        result: data 
      };
    } catch (error) {
      return { error: "Failed to fetch data" };
    }
  },
}
```

2. **Test the action** by asking the AI assistant to use it.

## Troubleshooting

### Action Not Working

**Symptom**: AI doesn't call your action or returns errors

**Solutions**:
1. Check that the backend is running (`http://localhost:8000`)
2. Verify the action name and parameters are correct
3. Test the backend endpoint directly with curl or browser
4. Check browser console for error messages

### Context Not Available

**Symptom**: AI doesn't know about page data

**Solutions**:
1. Ensure `useCopilotReadable` is called in the component
2. Check that data is loaded before setting context
3. Verify the description is clear and semantic

### Build Errors

**Symptom**: TypeScript errors during build

**Solutions**:
1. Ensure all handler functions use `args: any` parameter type
2. Check that all imports are correct
3. Run `npm install` to ensure dependencies are up to date

## Performance Considerations

### Action Handlers
- Actions make HTTP requests to the backend
- Consider caching responses for frequently accessed data
- Handle errors gracefully to avoid breaking the chat experience

### Context Updates
- `useCopilotReadable` updates whenever the value changes
- Large datasets should be summarized or filtered
- Consider debouncing rapid updates

## Security Notes

### API Access
- Actions run on the server side (Next.js API route)
- Backend URL is only exposed to the Next.js server
- User authentication should be handled by your existing middleware

### Data Privacy
- The AI has access to data provided via actions and context
- Sensitive data should be filtered before passing to CopilotKit
- Consider implementing action-level authorization if needed

## Future Enhancements

### Potential Additions
1. **Report Generation Action** - Allow AI to trigger new report creation
2. **Data Filtering** - Let AI filter reports by various criteria
3. **Export Functions** - Enable AI to trigger PDF downloads
4. **Comparative Analysis** - Add action to compare multiple reports
5. **
