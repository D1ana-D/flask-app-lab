import logging
from flask import render_template, request, redirect, url_for, flash
from app.forms import ContactForm

logging.basicConfig(
    filename='contact_log.txt',
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s'
)

def init_routes(app):
    @app.route('/')
    @app.route('/resume')
    def resume():
        return render_template('resume.html', title="Резюме - Дацьо Діана")

    @app.route('/contacts', methods=['GET', 'POST'])
    def contacts():
        form = ContactForm()
        if form.validate_on_submit():
            logging.info(
                f"Contact Form Submission: Name={form.name.data}, Email={form.email.data}, "
                f"Phone={form.phone.data}, Subject={form.subject.data}, Message={form.message.data}"
            )
            flash("Ваше повідомлення успішно надіслано та збережено!", "success")
            return redirect(url_for('contacts'))
        return render_template('contacts.html', title="Контакти - Дацьо Діана", form=form)

    @app.route('/homepage')
    def home():
        agent = request.user_agent.string
        return render_template('resume.html', title="Головна", agent=agent)