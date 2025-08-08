# Flask Webhook App for Square Integration

This app:

- Receives Square Webhook events
- Validates HMAC signature
- Generates a time-limited registration URL
- Sends it via email (using SendGrid)

## How to deploy

1. Push to GitHub
2. Connect to Render
3. Set the following environment variables:

- `SQUARE_SIGNATURE_KEY`
- `TOKEN_SECRET_KEY`
- `SENDGRID_API_KEY`
- `FROM_EMAIL`

