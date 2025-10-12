# CopilotKit Setup Instructions

## ⚠️ IMPORTANT: OpenAI API Key Required

CopilotKit requires an OpenAI API key to function. Without it, the chat interface will not appear in the UI.

## Quick Setup Steps

### 1. Get an OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in to your account
3. Navigate to **API Keys** in your account settings
4. Click **Create new secret key**
5. Copy the key (it starts with `sk-`)

**Note**: You'll need to add billing information to your OpenAI account to use the API.

### 2. Add the API Key to Your Environment

Open `web/.env.local` and replace the placeholder with your actual key:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
OPENAI_API_KEY=sk-your-actual-openai-key-here
```

**Important**: 
- Never commit your `.env.local` file to Git
- The `.env.local` file is already in `.gitignore`
- Keep your API key secure

### 3. Restart the Application

After adding the API key, restart your application:

```bash
# Stop the current process (Ctrl+C)
./run.sh
```

### 4. Verify CopilotKit is Working

1. Navigate to `http://localhost:3000/dashboard`
2. Log in if needed
3. Look for a **chat icon** in the bottom-right corner
4. Click it to open the AI assistant

## Troubleshooting

### Chat Icon Not Appearing

**Possible Causes:**

1. **Missing or Invalid OpenAI API Key**
   - Check that `OPENAI_API_KEY` is set in `web/.env.local`
   - Verify the key starts with `sk-`
   - Ensure you've restarted the application after adding the key

2. **OpenAI Account Issues**
   - Verify your OpenAI account has billing set up
   - Check your API usage limits haven't been exceeded
   - Visit [OpenAI Usage](https://platform.openai.com/usage) to check

3. **Browser Console Errors**
   - Open browser DevTools (F12)
   - Check the Console tab for errors
   - Common errors:
     - `401 Unauthorized` = Invalid API key
     - `429 Too Many Requests` = Rate limit exceeded
     - `500 Server Error` = Check backend logs

4. **Not on Authenticated Pages**
   - CopilotPopup only appears on authenticated pages
   - Make sure you're logged in
   - Navigate to `/dashboard` or any dashboard page

### Testing the Integration

Once the chat appears, try these test queries:

```
"Show me all my reports"
"What's the latest report about?"
"List all reports with scores above 70"
```

On a report detail page:
```
"What are the main culture clashes?"
"Summarize this report"
"What growth opportunities exist?"
```

## Cost Considerations

### OpenAI API Pricing (as of 2024)

Using `gpt-4o-mini` (configured in the integration):
- **Input**: ~$0.15 per 1M tokens
- **Output**: ~$0.60 per 1M tokens

**Typical Usage:**
- A simple question/answer: ~500-1000 tokens (~$0.0005-0.001)
- Complex analysis request: ~2000-4000 tokens (~$0.002-0.004)

**Monthly Estimates:**
- Light usage (10 queries/day): ~$1-2/month
- Moderate usage (50 queries/day): ~$5-10/month
- Heavy usage (200 queries/day): ~$20-40/month

### Alternative: Use Your Own LLM

If you prefer not to use OpenAI, you can modify the `OpenAIAdapter` to use:
- Azure OpenAI
- Anthropic Claude
- Local models via Ollama
- Other OpenAI-compatible APIs

See [CopilotKit Adapters Documentation](https://docs.copilotkit.ai/reference/runtime/adapters) for details.

## Configuration Options

### Changing the AI Model

Edit `web/src/app/api/copilotkit/route.ts`:

```typescript
serviceAdapter: new OpenAIAdapter({ 
  model: "gpt-4o-mini", // Change to: gpt-4, gpt-4-turbo, etc.
}),
```

**Available Models:**
- `gpt-4o-mini` - Fast, cost-effective (recommended)
- `gpt-4o` - More capable, higher cost
- `gpt-4-turbo` - Latest GPT-4, balanced
- `gpt-3.5-turbo` - Cheapest, less capable

### Customizing the Chat UI

Edit `web/src/app/(pages)/(authed)/layout.tsx`:

```typescript
<CopilotPopup
  labels={{
    title: "DealWitIt AI Assistant",
    initial: "Hi! How can I help with your cultural due diligence analysis?",
  }}
  defaultOpen={false} // Set to true to open by default
/>
```

## Security Best Practices

### Environment Variables

1. **Never commit `.env.local`** to version control
2. **Use different keys** for development and production
3. **Rotate keys regularly** if exposed
4. **Set usage limits** in OpenAI dashboard

### API Key Protection

The OpenAI API key is only accessible on the server side (Next.js API route), not exposed to the browser. The integration is secure by default.

### Rate Limiting

Consider adding rate limiting to the CopilotKit endpoint:

```typescript
// In web/src/app/api/copilotkit/route.ts
// Add rate limiting middleware here
```

## Support

### CopilotKit Resources
- [Official Documentation](https://docs.copilotkit.ai)
- [GitHub Repository](https://github.com/CopilotKit/CopilotKit)
- [Discord Community](https://discord.gg/copilotkit)

### DealWitIt Integration
- See `COPILOTKIT_BACKEND_INTEGRATION.md` for technical details
- See `COPILOTKIT_INTEGRATION.md` for initial setup documentation

## Next Steps

Once CopilotKit is working:

1. **Explore the AI Features**
   - Ask questions about your reports
   - Get summaries and insights
   - Analyze cultural compatibility

2. **Customize the Experience**
   - Add more custom actions
   - Enhance context awareness
   - Improve prompts and responses

3. **Monitor Usage**
   - Check OpenAI usage dashboard
   - Track costs and optimize
   - Adjust model selection as needed

## Common Questions

**Q: Do I need to pay for CopilotKit?**
A: CopilotKit itself is open source and free. You only pay for the OpenAI API usage.

**Q: Can I use this without OpenAI?**
A:
