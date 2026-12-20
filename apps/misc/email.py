from django.core.mail.backends import console


class EmailBackend(console.EmailBackend):
    """
    Console backend for development that prints the decoded text, so that long
    links stay on one line. HTML versions and attachments are not shown.
    """

    def write_message(self, message):
        self.stream.write(
            f'From: {message.from_email}\n'
            f'To: {", ".join(message.recipients())}\n'
            f'Subject: {message.subject}\n\n'
            f'{message.body}\n'
            f'{"-" * 79}\n'
        )
