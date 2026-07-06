---
name: "agent-reviewer"
description: "Reviews AI agent code for performance, security, and bugs. Invoke when user asks to review agent-related code or before deploying agent systems."
---

# Agent Code Reviewer

This skill reviews AI agent code (LangGraph, LangChain, etc.) with focus on performance optimization, security vulnerabilities, and bug detection.

## When to Invoke

- User asks to review agent code
- Before deploying agent systems to production
- After implementing new agent features
- When experiencing performance issues with agents
- Before merging agent-related pull requests

## Review Checklist

### Performance Optimization

- **State Management**: Check if state is properly managed and not growing unbounded
- **Memory Usage**: Look for memory leaks in long-running agents
- **Checkpointing**: Verify checkpointers are configured correctly for persistence
- **Tool Usage**: Ensure tools are not called unnecessarily or in loops
- **LLM Calls**: Check for redundant or excessive LLM API calls
- **Caching**: Verify if caching mechanisms are used where appropriate
- **Async Operations**: Check if async/await is used properly for I/O operations

### Security

- **API Keys**: Ensure no hardcoded API keys or secrets in code
- **Input Validation**: Check if user inputs are properly validated before use
- **Prompt Injection**: Look for vulnerabilities to prompt injection attacks
- **Tool Access**: Verify tools have proper access controls
- **Environment Variables**: Ensure sensitive data is loaded from environment variables
- **Error Messages**: Check if error messages leak sensitive information
- **Rate Limiting**: Verify if API calls have rate limiting

### Bug Detection

- **Error Handling**: Check if all exceptions are properly caught and handled
- **Type Safety**: Verify type hints are used and consistent
- **Null Checks**: Look for potential None/null reference errors
- **Edge Cases**: Check if edge cases are handled (empty inputs, missing data)
- **Race Conditions**: Look for potential race conditions in concurrent operations
- **Infinite Loops**: Check for potential infinite loops in agent workflows
- **State Corruption**: Verify state transitions are valid and consistent

## Review Process

1. **Understand the Agent Architecture**
   - Identify agent components (nodes, edges, state schema)
   - Understand the workflow and data flow
   - Check dependencies and integrations

2. **Analyze Code Structure**
   - Review node functions for performance issues
   - Check state schema for potential memory issues
   - Verify routing logic for correctness

3. **Security Audit**
   - Scan for hardcoded secrets
   - Check input validation
   - Review tool configurations

4. **Bug Hunt**
   - Trace error handling paths
   - Check for unhandled edge cases
   - Verify state consistency

5. **Generate Report**
   - List findings by category (Performance, Security, Bugs)
   - Prioritize issues (Critical, High, Medium, Low)
   - Provide actionable recommendations

## Output Format

Provide a structured review report:

```markdown
# Agent Code Review Report

## Critical Issues
- [Issue 1]
- [Issue 2]

## Performance Issues
- [Issue 1]
- [Issue 2]

## Security Concerns
- [Issue 1]
- [Issue 2]

## Bugs & Potential Issues
- [Issue 1]
- [Issue 2]

## Recommendations
1. [Recommendation 1]
2. [Recommendation 2]
```

## Common Issues in Agent Code

### Performance
- Not using `MemorySaver` or other checkpointers
- Accumulating too much data in state without cleanup
- Making synchronous LLM calls in loops
- Not using streaming for long responses

### Security
- Hardcoding API keys in source code
- Not validating user inputs before passing to LLM
- Exposing internal system prompts
- Not sanitizing tool outputs

### Bugs
- Missing error handling in node functions
- Not checking if state fields exist before accessing
- Incorrect routing logic
- Race conditions in concurrent state updates

## Example Review

When reviewing an agent file like `planner.py`:

1. Check if `create_learning_agent()` uses a checkpointer
2. Verify if state schema includes all necessary fields
3. Look for hardcoded model names or API keys
4. Check if node functions handle exceptions properly
5. Verify if LLM calls are optimized (caching, batching)
6. Check for potential infinite loops in routing

## Notes

- Always provide code examples for fixes
- Prioritize critical security issues
- Consider the specific use case when making recommendations
- Be constructive and helpful in feedback