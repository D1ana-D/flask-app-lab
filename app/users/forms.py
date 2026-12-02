from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Regexp
from sqlalchemy import select
from app import db
from .models import User


class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=4, max=16),
        Regexp(
            r'^[A-Za-z][A-Za-z0-9_.]*$',
            message="Username must have only letters, numbers, dots or underscores."
        )
    ])
    email = StringField('Email', validators=[
        DataRequired(),
        Email()
    ])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=6)
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message="Паролі повинні співпадати.")
    ])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = db.session.execute(
            select(User).where(User.username == username.data)
        ).scalar_one_or_none()
        if user:
            raise ValidationError(f"Користувач з іменем {username.data} вже існує.")

    def validate_email(self, email):
        user = db.session.execute(
            select(User).where(User.email == email.data)
        ).scalar_one_or_none()
        if user:
            raise ValidationError(f"Користувач з таким емейлом {email.data} вже існує.")


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[
        DataRequired(),
        Email()
    ])
    password = PasswordField('Password', validators=[
        DataRequired()
    ])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')