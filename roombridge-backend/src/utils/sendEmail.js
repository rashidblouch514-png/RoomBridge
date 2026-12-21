const nodemailer = require("nodemailer");

/**
 * Create a nodemailer transporter.
 *
 * Original used `parseInt(process.env.EMAIL_PORT) || 587` but
 * parseInt('465') === 465 which is truthy, so the fallback never applies —
 * that's actually fine. The real bug: `secure` was set as a string comparison
 * `process.env.EMAIL_PORT === '465'` which works, but the check for a numeric
 * env var that's been parsed is unreliable. Normalise to a number before comparing.
 */
const createTransporter = () => {
  const port = parseInt(process.env.EMAIL_PORT, 10) || 587;
  const secure = port === 465; // 465 uses SMTPS (TLS from start), 587 uses STARTTLS

  return nodemailer.createTransport({
    host: process.env.EMAIL_HOST || "smtp.gmail.com",
    port,
    secure,
    auth: {
      user: process.env.EMAIL_USER,
      pass: process.env.EMAIL_PASS,
    },
    // Add connection timeout to prevent hanging forever on bad SMTP config
    connectionTimeout: 10000, // 10 seconds
    greetingTimeout: 5000,
    socketTimeout: 10000,
  });
};

/* ── Base sender ─────────────────────────────────────────── */

/**
 * Send an email.
 *
 * Original swallowed ALL errors via console.error. This means
 * forgotPassword emails failing silently would leave users unable to reset
 * their password with no feedback. Now we throw errors so the caller
 * (auth.controller forgotPassword) can catch and respond appropriately.
 *
 * Callers that want fire-and-forget (welcome emails) should catch errors
 * themselves:  sendEmail({...}).catch(err => console.error(err.message));
 *
 * @param {object} options
 * @param {string} options.to      - Recipient email
 * @param {string} options.subject - Email subject
 * @param {string} options.html    - HTML body
 * @throws {Error} if mail delivery fails
 */
const sendEmail = async ({ to, subject, html }) => {
  const transporter = createTransporter();
  const info = await transporter.sendMail({
    from: `"RoomBridge" <${process.env.EMAIL_FROM || process.env.EMAIL_USER}>`,
    to,
    subject,
    html,
  });
  console.log(`📧 Email sent to ${to}: ${info.messageId}`);
  return info;
};

/* ── Shared layout wrapper ───────────────────────────────── */
const layout = (content) => `
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>RoomBridge</title>
</head>
<body style="margin:0;padding:0;background-color:#f1f5f9;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;-webkit-font-smoothing:antialiased;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#f1f5f9;padding:40px 16px;">
    <tr>
      <td align="center">
        <!-- Main Card Container -->
        <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background-color:#ffffff;border:1px solid #e2e8f0;border-radius:16px;overflow:hidden;box-shadow:0 10px 15px -3px rgba(0,0,0,0.05),0 4px 6px -2px rgba(0,0,0,0.05);">
          <!-- Top gold line decoration -->
          <tr>
            <td height="6" style="background-color:#f59e0b;font-size:0;line-height:0;margin:0;padding:0;"></td>
          </tr>
          <!-- Header -->
          <tr>
            <td style="background-color:#1a3a5c;padding:32px;text-align:center;">
              <h1 style="margin:0;color:#ffffff;font-size:26px;font-weight:800;letter-spacing:-0.025em;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">RoomBridge</h1>
              <p style="margin:6px 0 0;color:#93c5fd;font-size:13px;font-weight:500;letter-spacing:0.02em;">Smart Room Rental &amp; Roommate Portal</p>
            </td>
          </tr>
          <!-- Content Body -->
          <tr>
            <td style="background-color:#ffffff;padding:40px 32px;color:#334155;">
              ${content}
            </td>
          </tr>
          <!-- Footer -->
          <tr>
            <td style="background-color:#f8fafc;padding:24px 32px;text-align:center;border-top:1px solid #f1f5f9;">
              <p style="margin:0;color:#64748b;font-size:12px;line-height:1.6;">
                &copy; ${new Date().getFullYear()} RoomBridge Pakistan. All rights reserved.<br>
                Connecting seekers with verified rooms and compatible roommates.
              </p>
              <p style="margin:8px 0 0;font-size:12px;">
                <a href="${process.env.CLIENT_URL || "http://localhost:5173"}"
                   style="color:#2c5f8a;text-decoration:none;font-weight:600;">roombridge.pk</a>
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>`;

/* ── Email templates ─────────────────────────────────────── */

/**
 * Welcome email after successful registration.
 * @param {string} name
 */
const welcomeEmail = (name) =>
  layout(`
    <h2 style="color:#1a3a5c;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">Welcome, ${name}! 🎉</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      Your RoomBridge account is ready. Browse thousands of verified rooms
      across Pakistan, find compatible roommates, and connect with owners — all in one place.
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/listings"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        Browse Rooms
      </a>
    </div>
    <p style="margin:24px 0 0;line-height:1.5;font-size:13px;color:#64748b;border-top:1px solid #f1f5f9;padding-top:16px;">
      If you didn't create this account, please contact us immediately.
    </p>
  `);

/**
 * Email verification email with a time-limited link.
 * @param {string} name
 * @param {string} verifyURL
 */
const verificationEmail = (name, verifyURL) =>
  layout(`
    <h2 style="color:#1a3a5c;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">Verify Your Email Address</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${name}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      Thanks for signing up for RoomBridge! Please verify your email address
      by clicking the button below. <strong>This link expires in 24 hours.</strong>
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${verifyURL}"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        Verify My Email
      </a>
    </div>
    <div style="background-color:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:16px;margin:24px 0;">
      <p style="margin:0 0 6px;font-size:12px;font-weight:600;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;">Or copy and paste this link:</p>
      <a href="${verifyURL}" style="color:#2c5f8a;word-break:break-all;font-size:13px;text-decoration:underline;">${verifyURL}</a>
    </div>
    <p style="margin:0;line-height:1.5;font-size:13px;color:#64748b;">
      If you didn't create this account, you can safely ignore this email.
    </p>
  `);

/**
 * Password reset email with a time-limited link.
 * @param {string} name
 * @param {string} resetURL
 */
const resetPasswordEmail = (name, resetURL) =>
  layout(`
    <h2 style="color:#1a3a5c;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">Reset Your Password 🔒</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${name}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      You requested a password reset. Click the button below to set a new password.
      <strong>This link expires in 15 minutes.</strong>
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${resetURL}"
         style="background-color:#ef4444;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(239,68,68,0.2);">
        Reset Password
      </a>
    </div>
    <div style="background-color:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:16px;margin:24px 0;">
      <p style="margin:0 0 6px;font-size:12px;font-weight:600;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;">Or copy and paste this link:</p>
      <a href="${resetURL}" style="color:#2c5f8a;word-break:break-all;font-size:13px;text-decoration:underline;">${resetURL}</a>
    </div>
    <p style="margin:0;line-height:1.5;font-size:13px;color:#64748b;">
      If you didn't request this, you can safely ignore this email. Your password won't change.
    </p>
  `);

/**
 * Booking accepted notification to the seeker.
 * @param {string} seekerName
 * @param {string} listingTitle
 */
const bookingAcceptedEmail = (seekerName, listingTitle) =>
  layout(`
    <h2 style="color:#10b981;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">Booking Approved! 🎉</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${seekerName}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      Great news! The owner has <strong>accepted</strong> your booking request for:
    </p>
    <div style="background-color:#ecfdf5;border:1px solid #a7f3d0;border-radius:8px;padding:20px;margin:24px 0;">
      <p style="margin:0;color:#065f46;font-weight:700;font-size:16px;">🏠 ${listingTitle}</p>
    </div>
    <p style="margin:0 0 24px;line-height:1.6;font-size:15px;color:#334155;">
      You can now contact the owner directly through your dashboard to arrange move-in details.
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/seeker/requests"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        View My Bookings
      </a>
    </div>
  `);

/**
 * Booking rejected notification to the seeker.
 * @param {string} seekerName
 * @param {string} listingTitle
 * @param {string} [reason]
 */
const bookingRejectedEmail = (seekerName, listingTitle, reason = "") =>
  layout(`
    <h2 style="color:#ef4444;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">Booking Request Update</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${seekerName}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      Unfortunately, the owner has <strong>declined</strong> your booking request for:
    </p>
    <div style="background-color:#fef2f2;border:1px solid #fecaca;border-radius:8px;padding:20px;margin:24px 0;">
      <p style="margin:0;color:#991b1b;font-weight:700;font-size:16px;">🏠 ${listingTitle}</p>
      ${
        reason
          ? `<p style="margin:8px 0 0;font-size:14px;color:#7f1d1d;line-height:1.5;"><strong>Reason from owner:</strong> "${reason}"</p>`
          : ""
      }
    </div>
    <p style="margin:0 0 24px;line-height:1.6;font-size:15px;color:#334155;">
      Don't be discouraged — there are thousands of other verified rooms on RoomBridge!
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/listings"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        Browse More Rooms
      </a>
    </div>
  `);

/**
 * Booking request notification to listing owner.
 */
const newBookingRequestEmail = (ownerName, seekerName, listingTitle, city, rent, message, moveInDate) =>
  layout(`
    <h2 style="color:#1a3a5c;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">New Booking Request Received 📬</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${ownerName}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      <strong>${seekerName}</strong> is interested in your room and has submitted a new booking request:
    </p>
    <div style="background-color:#f0f9ff;border:1px solid #bae6fd;border-radius:8px;padding:20px;margin:24px 0;">
      <p style="margin:0;font-weight:700;font-size:16px;color:#0369a1;">🏠 ${listingTitle}</p>
      <p style="margin:4px 0 0;font-size:13px;color:#0284c7;">${city} · PKR ${(rent || 0).toLocaleString()}/month</p>
    </div>
    <div style="background-color:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:16px;margin:24px 0;line-height:1.5;">
      <h4 style="margin:0 0 6px;font-size:12px;font-weight:600;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;">Message from seeker:</h4>
      <p style="margin:0;font-style:italic;color:#334155;font-size:14px;">"${message.trim()}"</p>
      ${
        moveInDate
          ? `<p style="margin:12px 0 0;font-size:13px;color:#334155;"><strong>Preferred Move-in Date:</strong> ${new Date(moveInDate).toLocaleDateString("en-PK")}</p>`
          : ""
      }
    </div>
    <p style="margin:0 0 24px;line-height:1.6;font-size:15px;color:#334155;">
      Please log in to your owner dashboard to review this request and take action.
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/owner/bookings"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        Manage Booking Requests
      </a>
    </div>
  `);

/**
 * Booking cancelled notification to listing owner.
 */
const bookingCancelledEmail = (ownerName, seekerName, listingTitle) =>
  layout(`
    <h2 style="color:#ef4444;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">Booking Request Cancelled</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${ownerName}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      We wanted to let you know that the seeker <strong>${seekerName}</strong> has cancelled their booking request for your listing:
    </p>
    <div style="background-color:#fef2f2;border:1px solid #fecaca;border-radius:8px;padding:20px;margin:24px 0;">
      <p style="margin:0;font-weight:700;font-size:16px;color:#991b1b;">🏠 ${listingTitle}</p>
    </div>
    <p style="margin:0 0 24px;line-height:1.6;font-size:15px;color:#334155;">
      Your listing has been updated and is now accepting new inquiries.
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/owner/bookings"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        View Booking Requests
      </a>
    </div>
  `);

/**
 * Listing rejected notification to listing owner.
 */
const listingRejectedEmail = (ownerName, listingTitle, reason) =>
  layout(`
    <h2 style="color:#ef4444;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">Listing Review Update ❌</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${ownerName}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      Thank you for posting your listing <strong>"${listingTitle}"</strong> on RoomBridge.
    </p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      Unfortunately, during our moderation review, we found that your listing did not comply with our guidelines and has been <strong>declined</strong>.
    </p>
    <div style="background-color:#fef2f2;border:1px solid #fecaca;border-radius:8px;padding:20px;margin:24px 0;">
      <h4 style="margin:0 0 8px;font-size:12px;font-weight:700;color:#991b1b;text-transform:uppercase;letter-spacing:0.05em;">Reason for rejection:</h4>
      <p style="margin:0;font-size:14px;color:#7f1d1d;line-height:1.5;">${reason || "Does not comply with terms"}</p>
    </div>
    <p style="margin:0 0 24px;line-height:1.6;font-size:15px;color:#334155;">
      You can resolve the issues by editing the details and resubmitting it for review.
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/owner/listings"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        Edit My Listings
      </a>
    </div>
  `);

/**
 * Listing deactivated notification to listing owner.
 */
const listingDeactivatedEmail = (ownerName, listingTitle) =>
  layout(`
    <h2 style="color:#f59e0b;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">Listing Deactivated ⚠️</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${ownerName}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      Your listing <strong>"${listingTitle}"</strong> has been <strong>deactivated</strong> by an administrator and is no longer visible in searches.
    </p>
    <p style="margin:0 0 24px;line-height:1.6;font-size:15px;color:#334155;">
      If you believe this deactivation was done in error or would like to reactivate your listing, please contact our support team.
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/owner/listings"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        Manage My Listings
      </a>
    </div>
  `);

/**
 * New user report alert notification to admins.
 */
const newReportAdminEmail = (reporterName, reporterEmail, reporterRole, targetType, targetName, targetDetails, reason, description, reportId) =>
  layout(`
    <h2 style="color:#ef4444;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">🚨 New Moderation Report</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      A new user report has been submitted and requires immediate moderation review.
    </p>

    <table width="100%" cellpadding="0" cellspacing="0" style="margin:20px 0;border-collapse:collapse;">
      <!-- Reporter Section -->
      <tr>
        <td style="background-color:#f8fafc;border:1px solid #e2e8f0;padding:16px;border-radius:8px;">
          <h4 style="margin:0 0 8px;font-size:12px;font-weight:700;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;font-family:'Inter',-apple-system,sans-serif;">Reporter Information</h4>
          <p style="margin:0 0 4px;font-size:14px;color:#334155;"><strong>Name:</strong> ${reporterName}</p>
          <p style="margin:0 0 4px;font-size:14px;color:#334155;"><strong>Email:</strong> ${reporterEmail}</p>
          <p style="margin:0;font-size:14px;color:#334155;"><strong>Role:</strong> ${reporterRole}</p>
        </td>
      </tr>
      <tr><td style="height:12px;"></td></tr>
      <!-- Reported Target Section -->
      <tr>
        <td style="background-color:#f8fafc;border:1px solid #e2e8f0;padding:16px;border-radius:8px;">
          <h4 style="margin:0 0 8px;font-size:12px;font-weight:700;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;font-family:'Inter',-apple-system,sans-serif;">Reported Target (${targetType})</h4>
          <p style="margin:0 0 4px;font-size:14px;color:#334155;"><strong>Name/Title:</strong> ${targetName}</p>
          ${targetDetails}
        </td>
      </tr>
      <tr><td style="height:12px;"></td></tr>
      <!-- Details Section -->
      <tr>
        <td style="background-color:#fff7ed;border:1px solid #fdba74;padding:16px;border-radius:8px;">
          <h4 style="margin:0 0 8px;font-size:12px;font-weight:700;color:#9a3412;text-transform:uppercase;letter-spacing:0.05em;font-family:'Inter',-apple-system,sans-serif;">Report Details</h4>
          <p style="margin:0 0 4px;font-size:14px;color:#334155;"><strong>Reason:</strong> ${reason}</p>
          <p style="margin:0 0 4px;font-size:14px;color:#334155;"><strong>Description:</strong> "${description}"</p>
          <p style="margin:0;font-size:14px;color:#334155;"><strong>Report ID:</strong> ${reportId}</p>
        </td>
      </tr>
    </table>

    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/admin/reports"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        Open Reports Dashboard
      </a>
    </div>
  `);

/**
 * Report submission confirmation to the reporter.
 */
const reportAcknowledgmentEmail = (reporterName, reportId) =>
  layout(`
    <h2 style="color:#1a3a5c;font-size:20px;font-weight:700;margin:0 0 16px;font-family:'Inter',-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;">We Received Your Report</h2>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">Hi <strong>${reporterName}</strong>,</p>
    <p style="margin:0 0 16px;line-height:1.6;font-size:15px;color:#334155;">
      Thank you for submitting your report. The RoomBridge safety team has received the details and is currently investigating the issue.
    </p>
    <div style="background-color:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:20px;margin:24px 0;">
      <p style="margin:0 0 4px;font-size:14px;color:#334155;"><strong>Report ID:</strong> ${reportId}</p>
      <p style="margin:0;font-size:14px;color:#334155;"><strong>Status:</strong> Pending Admin Review</p>
    </div>
    <p style="margin:0 0 24px;line-height:1.6;font-size:15px;color:#334155;">
      We take user safety and platform trust very seriously. We will notify you when action has been taken.
    </p>
    <div style="text-align:center;margin:32px 0;">
      <a href="${process.env.CLIENT_URL || "http://localhost:5173"}/seeker/dashboard"
         style="background-color:#1a3a5c;color:#ffffff;padding:12px 30px;border-radius:8px;
                text-decoration:none;font-weight:600;font-size:15px;display:inline-block;box-shadow:0 4px 6px -1px rgba(26,58,92,0.2);">
        Go to Dashboard
      </a>
    </div>
  `);

module.exports = {
  sendEmail,
  welcomeEmail,
  verificationEmail,
  resetPasswordEmail,
  bookingAcceptedEmail,
  bookingRejectedEmail,
  newBookingRequestEmail,
  bookingCancelledEmail,
  listingRejectedEmail,
  listingDeactivatedEmail,
  newReportAdminEmail,
  reportAcknowledgmentEmail,
};
