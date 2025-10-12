# CopilotKit Inspector Guide - Where Everything Is

## 🔍 Finding Actions, Readables, Context, and More

### 📍 Location of All CopilotKit Components

## 1. **Actions** (11 total)

**Location**: `web/src/app/api/copilotkit/route.ts`

All 11 backend actions are defined in the `actions` array:

```typescript
runtime: new CopilotRuntime({
  actions: [
    { name: "list_reports", ... },
    { name: "get_report_details", ... },
    { name: "get_report_summary", ... },
    { name: "analyze_cultural_compatibility", ... },
    { name: "get_culture_clashes", ... },
    { name: "get_growth_opportunities", ... },
    { name: "check_backend_health", ... },
    { name: "explain_compatibility_score", ... },
    { name: "compare_reports", ... },
    { name: "search_reports_by_company", ... },
    { name: "get_report_statistics", ... },
  ],
})
```

**View in code**: Lines 20-450 in `web/src/app/api/copilotkit/route.ts`

## 2. **Readables** (Context Providers)

### Dashboard Context
**Location**: `web/src/app/(pages)/(authed)/dashboard/page.tsx`
**Lines**: ~58-70

```typescript
useCopilotReadable({
  description: "Dashboard overview with available reports...",
  value: {
    page: "Dashboard",
    available_reports: [...],
    total_reports: reports?.length || 0,
    demo_report_available: !!demoReport,
    user_action: isPristine ? "viewing_dashboard" : "creating_report",
  },
});
```

### Reports List Context
**Location**: `web/src/app/(pages)/(authed)/dashboard/reports/page.tsx`
**Lines**: ~58-62

```typescript
useCopilotReadable({
  description: "List of all cultural due diligence reports...",
  value: reports || [],
});
```

### Individual Report Context
**Location**: `web/src/app/(pages)/(authed)/dashboard/reports/[id]/page.tsx`
**Lines**: ~26-39

```typescript
useCopilotReadable({
  description: "The currently viewed cultural due diligence report...",
  value: report ? {
    id: report.id,
    title: report.title,
    acquirer: report.acquirer_brand,
    target: report.target_brand,
    compatibility_score: report.analysis?.cultural_compatibility_score,
    // ... more fields
  } : null,
});
```

## 3. **Agent Status & Messages**

### Runtime Configuration
**Location**: `web/src/app/api/copilotkit/route.ts`
**Lines**: 18-20

```typescript
runtime: new CopilotRuntime({
  actions: [...],
}),
serviceAdapter: new OpenAIAdapter({ 
  model: "gpt-4o-mini",
}),
```

### Chat UI
**Location**: `web/src/app/(pages)/(authed)/layout.tsx`
**Line**: 28

```typescript
<CopilotPopup />
```

## 4. **Context (Full Application Context)**

### Root Provider
**Location**: `web/src/app/layout.tsx`
**Lines**: 40-44

```typescript
<CopilotKit 
  runtimeUrl="/api/copilotkit"
  publicApiKey="ck_pub_a21c9b4bd5dbd3edd0c9e4edbded8100"
>
  <AppProviders apiUrl={apiUrl}>{children}</AppProviders>
  <Toaster richColors position="bottom-right" />
</CopilotKit>
```

## 🛠️ How to Inspect in Development

### Method 1: Browser DevTools

1. **Open DevTools** (F12 or Cmd+Opt+I)
2. **Go to Network tab**
3. **Filter by**: `/api/copilotkit`
4. **Interact with CopilotKit chat**
5. **View request/response**:
   - Request body shows: user messages, context
   - Response shows: AI responses, action calls

### Method 2: Console Logging

Add to `web/src/app/api/copilotkit/route.ts`:

```typescript
handler: async (args: any) => {
  console.log('Action called:', actionName, 'with args:', args);
  // ... rest of handler
  console.log('Action result:', result);
  return result;
}
```

### Method 3: React DevTools

1. Install React DevTools browser extension
2. Open React DevTools
3. Search for `CopilotKit` components
4. View props and state in real-time

### Method 4: Component Inspector

Add logging to readable contexts:

```typescript
useCopilotReadable({
  description: "...",
  value: (() => {
    const contextValue = { /* your data */ };
    console.log('Context updated:', contextValue);
    return contextValue;
  })(),
});
```

## 📊 Quick Reference Map

```
Project Structure
├── web/src/app/
│   ├── layout.tsx                          → CopilotKit Provider (root context)
│   ├── api/copilotkit/route.ts            → All 11 Actions + Runtime config
│   └── (pages)/(authed)/
│       ├── layout.tsx                      → CopilotPopup component
│       ├── dashboard/
│       │   └── page.tsx                    → Dashboard Readable (context)
│       └── dashboard/reports/
│           ├── page.tsx                    → Reports List Readable (context)
│           └── [id]/page.tsx              → Report Detail Readable (context)
```

## 🔍 Debugging Checklist

### To Check Actions:
- [ ] View `web/src/app/api/copilotkit/route.ts` lines 20-450
- [ ] Check browser Network tab for `/api/copilotkit` calls
- [ ] Add console.log in action handlers

### To Check Readables (Context):
- [ ] View `dashboard/page.tsx` line ~58-70
- [ ] View `reports/page.tsx` line ~58-62  
- [ ] View `reports/[id]/page.tsx` line ~26-39
- [ ] Add console.log in useCopilotReadable calls

### To Check Messages:
- [ ] Open browser DevTools → Network tab
- [ ] Filter by `/api/copilotkit`
- [ ] Check request/response payloads
- [ ] View message history in chat UI

### To Check Agent Status:
- [ ] Verify OpenAI API key in `web/.env.local`
- [ ] Check model config in `route.ts` line ~452
- [ ] Test with: "Is the backend running?"
- [ ] View console for any errors

## 📝 Example: Full Debugging Session

```bash
# 1. Start application
./run.sh

# 2. Open browser to http://localhost:3000/dashboard
# 3. Open DevTools (F12)
# 4. Go to Console tab
# 5. Go to Network tab
# 6. Click CopilotKit chat icon
# 7. Type: "Show me all my reports"

# In Console, you'll see:
# - Context updates from useCopilotReadable
# - Any custom console.logs

# In Network tab, you'll see:
# - POST to /api/copilotkit
# - Request body with:
#   * messages: [...]
#   * available actions: [...]
#   * context: {...}
# - Response with AI answer

# 8. Type: "What page am I on?"

# You'll see:
# - AI using the Dashboard context
# - Response mentioning current page

# 9. Navigate to Reports page
# 10. Type: "How many reports do I have?"

# You'll see:
# - New context from Reports page
# - AI using list_reports action
# - Response with count
```

## 🎯 What Each Component Does

### Actions
- **Purpose**: Execute backend operations
- **Triggered**: When AI decides to use them
- **View**: API route file, Network tab
- **Debug**: Add console.log in handlers

### Readables (Context)
- **Purpose**: Inform AI about current page state
- **Triggered**: Automatically when data changes
- **View**: Component files, Console logs
- **Debug**: Add console.log in useCopilotReadable

### Messages
- **Purpose**: Chat conversation history
- **Triggered**: On every user message
- **View**: Network tab, Chat UI
- **Debug**: Network request/response inspection

### Agent Status
- **Purpose**: Runtime configuration, model selection
- **Triggered**: On CopilotRuntime initialization
- **View**: API route configuration
- **Debug**: Check OpenAI API key, model config

### Context (Full App)
- **Purpose**: Root configuration for CopilotKit
- **Triggered**: On app mount
- **View**: Root layout.tsx
- **Debug**: Check provider props, runtime URL

## 🚀 Advanced: Custom Inspector

Want to build your own inspector? Add this component:

```typescript
// components/CopilotInspector.tsx
"use client";

import { useEffect } from 'react';

export function CopilotInspector() {
  useEffect(() => {
    // Log all CopilotKit activity
    const originalFetch = window.fetch;
    window.fetch = async (...args) => {
      const [url] = args;
      if (url === '/api/copilotkit') {
        console.group('🤖 CopilotKit Activity');
        console.log('Request:', args);
        const response = await originalFetch(...args);
        const clone = response.clone();
        const data = await clone.json();
        console.log('Response:', data);
        console.groupEnd();
        return response;
      }
      return originalFetch(...args);
    };
  }, []);

  return null;
}
```

Then add to your layout:
```typescript
{process.env.NODE_ENV === 'development' && <CopilotInspector />}
```

## 📚 Summary

**All CopilotKit components are in your codebase:**
- ✅ **11 Actions**: `web/src/app/api/copilotkit/route.ts`
- ✅ **3 Readables**: Dashboard, Reports List, Report Detail pages
- ✅ **Messages**: Visible in Network tab + Chat UI
- ✅ **Agent Status**: API route configuration
- ✅ **Context**: Root layout provider

**No external inspector needed** - everything is accessible through:
1. Your code files (see locations above)
2. Browser DevTools (Network + Console tabs)
3. React DevTools extension
4. Custom logging

Happy debugging! 🎉
