from .mailer import send_mail

if __name__ == "__main__":
    send_mail(
        subject="Hello!",
        body="""
        <html>
            <body>
                <h1 style="color: blue;">Hello!</h1>
                <p>This is an <strong>HTML email</strong>.</p>
            </body>
        </html>
        """,
    )
