import smtplib
import os
import html

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")


def send_email(subject, body, receiver, html_body=None):
    """
    Send an email using Gmail SMTP.

    Supports:
    1. Plain text emails
    2. HTML emails
    3. Custom HTML templates
    """

    try:
        # Check email configuration
        if not EMAIL_USER or not EMAIL_PASS:
            print("❌ Email credentials are missing in .env file.")
            return False

        if not receiver:
            print("❌ Receiver email address is missing.")
            return False

        # Create email message
        msg = MIMEMultipart("alternative")

        msg["Subject"] = subject
        msg["From"] = EMAIL_USER
        msg["To"] = receiver

        # ---------------------------------------
        # PLAIN TEXT VERSION
        # ---------------------------------------

        text_part = MIMEText(body, "plain", "utf-8")
        msg.attach(text_part)

        # ---------------------------------------
        # HTML EMAIL DESIGN
        # ---------------------------------------

        if html_body is None:

            safe_body = html.escape(body).replace("\n", "<br>")

            html_body = f"""
            <!DOCTYPE html>
            <html>
            <body style="
                margin:0;
                padding:20px;
                background-color:#f1f5f9;
                font-family:Arial,sans-serif;
            ">

                <div style="
                    max-width:600px;
                    margin:auto;
                    background:#ffffff;
                    border-radius:12px;
                    overflow:hidden;
                    border:1px solid #e2e8f0;
                ">

                    <!-- HEADER -->

                    <div style="
                        background:#0f172a;
                        color:white;
                        padding:25px;
                        text-align:center;
                    ">

                        <h1 style="margin:0;">
                            🌦️ RainAlert
                        </h1>

                        <p style="margin:8px 0 0;">
                            Smart Weather & Air Quality Monitoring
                        </p>

                    </div>

                    <!-- EMAIL CONTENT -->

                    <div style="
                        padding:25px;
                        color:#334155;
                    ">

                        <h2 style="color:#dc2626;">
                            ⚠️ RainAlert Notification
                        </h2>

                        <div style="
                            font-size:15px;
                            line-height:1.7;
                            color:#334155;
                        ">
                            {safe_body}
                        </div>

                        <!-- HEALTH ADVISORY -->

                        <div style="
                            background:#fef2f2;
                            padding:15px;
                            border-left:5px solid #dc2626;
                            border-radius:6px;
                            margin-top:20px;
                        ">

                            <h3 style="
                                color:#b91c1c;
                                margin-top:0;
                            ">
                                Health Advisory
                            </h3>

                            <p style="line-height:1.6;">
                                Avoid prolonged outdoor activities
                                and take precautions against
                                environmental conditions.
                            </p>

                        </div>

                    </div>

                    <!-- FOOTER -->

                    <div style="
                        background:#f8fafc;
                        padding:18px;
                        text-align:center;
                        color:#64748b;
                        font-size:12px;
                    ">

                        <p>
                            Stay informed. Stay protected.
                        </p>

                        <strong>RAIN ALERT TEAM</strong>

                        <p>
                            Smart Weather & Air Quality
                            Monitoring System
                        </p>

                    </div>

                </div>

            </body>
            </html>
            """

        # Attach HTML version
        html_part = MIMEText(html_body, "html", "utf-8")
        msg.attach(html_part)

        # ---------------------------------------
        # SEND EMAIL USING GMAIL SMTP
        # ---------------------------------------

        with smtplib.SMTP("smtp.gmail.com", 587) as server:

            server.starttls()

            server.login(EMAIL_USER, EMAIL_PASS)

            server.sendmail(
                EMAIL_USER,
                receiver,
                msg.as_string()
            )

        print("✅ Email sent successfully!")

        return True

    except Exception as e:

        print("❌ Email Error:", e)

        return False