# Direct Connection URL Whitelist

## Overview

The Direct Connection URL Whitelist feature allows administrators to restrict which API endpoints users can add as direct connections, providing enhanced security for organizations running internal LLM gateways.

## Use Case

Organizations often want to:
1. Allow users to provide their own API keys (for cost tracking and auditing)
2. Restrict connections to internal/approved endpoints only
3. Prevent data leakage to external APIs

Without this feature, `ENABLE_DIRECT_CONNECTIONS` is all-or-nothing: either users can add any URL, or they cannot add any URLs at all.

## Configuration

### Environment Variable

```env
ALLOWED_DIRECT_CONNECTION_URLS=https://internal-gateway.company.com/v1,https://backup-gateway.company.com/v1
```

- **Format**: Comma-separated list of allowed URLs
- **Optional**: If not set, no restrictions apply (backwards compatible)
- **Matching**: Supports exact matches and path prefixes

### Example Configurations

#### Single Internal Gateway
```env
ENABLE_DIRECT_CONNECTIONS=true
ALLOWED_DIRECT_CONNECTION_URLS=https://litellm.internal.company.com/v1
```

#### Multiple Approved Endpoints
```env
ENABLE_DIRECT_CONNECTIONS=true
ALLOWED_DIRECT_CONNECTION_URLS=https://primary-llm.company.com/v1,https://backup-llm.company.com/v1,http://localhost:11434/v1
```

#### No Restrictions (Default)
```env
ENABLE_DIRECT_CONNECTIONS=true
# ALLOWED_DIRECT_CONNECTION_URLS not set - allows any URL
```

## Behavior

### When Whitelist is Configured

- Users can only add connections to URLs in the whitelist
- Attempting to add an unlisted URL returns HTTP 403 with error message:
  ```
  Direct connections are restricted to allowed endpoints only. 
  Allowed endpoints: https://internal-gateway.com/v1, https://backup.com/v1
  ```

### When Whitelist is Not Configured

- All URLs are allowed (current behavior)
- Feature is completely backwards compatible

## URL Matching Rules

The validator uses flexible matching to handle various URL formats:

1. **Exact Match**: `https://api.company.com/v1` matches `https://api.company.com/v1`
2. **Path Prefix**: `https://api.company.com/v1/chat` matches whitelist entry `https://api.company.com/v1`
3. **Trailing Slashes**: Both `https://api.company.com/v1` and `https://api.company.com/v1/` are normalized

## Docker/Docker Compose Setup

### docker-compose.yml
```yaml
services:
  open-webui:
    image: ghcr.io/open-webui/open-webui:main
    environment:
      - ENABLE_DIRECT_CONNECTIONS=true
      - ALLOWED_DIRECT_CONNECTION_URLS=https://litellm.company.com/v1
    # ... other configuration
```

### .env file
```env
ENABLE_DIRECT_CONNECTIONS=true
ALLOWED_DIRECT_CONNECTION_URLS=https://internal-llm.company.com/v1,https://backup-llm.company.com/v1
```

## Security Considerations

### What This Feature Provides

✅ **Application-level URL validation**  
✅ **User-facing error messages**  
✅ **Flexible configuration**  
✅ **Backwards compatibility**  

### What This Feature Does NOT Provide

❌ **Network-level enforcement** - Determined users with container access could still make direct network requests  
❌ **Complete isolation** - Consider combining with network policies or firewall rules for defense-in-depth  

### Recommended Additional Security

For maximum security, combine this feature with:

1. **Network policies** (in Kubernetes/Docker Swarm)
2. **Firewall rules** (iptables, ufw)
3. **Monitoring and alerting** on connection attempts
4. **Regular security audits**

## Implementation Details

### Files Modified

- `backend/open_webui/utils/url_validator.py` (new) - Validation logic
- `backend/open_webui/routers/models.py` - Added validation in `create_new_model` endpoint

### API Behavior

When a user attempts to create a model with a direct connection:

```python
POST /api/models/create
{
  "id": "my-model",
  "base_url": "https://external-api.com/v1",
  "name": "My Model"
}
```

If `https://external-api.com/v1` is not in the whitelist, returns:
```json
{
  "detail": "Direct connections are restricted to allowed endpoints only. Allowed endpoints: https://internal.company.com/v1"
}
```

## Testing

### Test Case 1: Allowed URL
```bash
# Configuration
ALLOWED_DIRECT_CONNECTION_URLS=https://approved.com/v1

# Action: Add model with https://approved.com/v1
# Result: ✅ Success
```

### Test Case 2: Blocked URL
```bash
# Configuration  
ALLOWED_DIRECT_CONNECTION_URLS=https://approved.com/v1

# Action: Add model with https://external.com/v1
# Result: ❌ HTTP 403 with error message
```

### Test Case 3: No Whitelist
```bash
# Configuration
# ALLOWED_DIRECT_CONNECTION_URLS not set

# Action: Add model with any URL
# Result: ✅ Success (no restrictions)
```

## FAQ

### Q: Does this affect admin-configured connections?
**A:** No, this only affects user-created direct connections. Admin-configured connections through the Admin Panel are not restricted.

### Q: Can I use wildcards or regex?
**A:** Not currently. URLs must be explicitly listed. Path prefix matching is supported automatically.

### Q: What happens if I enable this after users have already added connections?
**A:** Existing connections continue to work. The validation only applies to new connections being created.

### Q: Does this work with Ollama/Anthropic/other providers?
**A:** Yes, it works with any provider when using direct connections. However, provider-specific settings (ENABLE_OLLAMA_API, etc.) should still be used to control those integrations.

## Migration Guide

### From Unrestricted to Whitelist

1. **Audit existing connections**: Check what URLs users are currently using
2. **Configure whitelist**: Add approved URLs to environment variable
3. **Test**: Verify users can still connect to allowed endpoints
4. **Deploy**: Update configuration and restart
5. **Communicate**: Inform users of the new restrictions

### Rolling Back

Simply remove the `ALLOWED_DIRECT_CONNECTION_URLS` environment variable and restart. The feature is completely optional.

## Support

For issues or questions:
- GitHub Issues: https://github.com/open-webui/open-webui/issues
- Discord: https://discord.gg/open-webui