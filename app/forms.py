from flask_wtf import FlaskForm
from wtforms import IntegerField, PasswordField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, ValidationError

from app.clinic import DEPARTMENTS
from app.models import User


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()], render_kw={'autocomplete': 'username'})
    password = PasswordField('Password', validators=[DataRequired()], render_kw={'autocomplete': 'current-password'})


class AccountForm(FlaskForm):
    name = StringField('Full name', validators=[DataRequired(), Length(max=64)], render_kw={'autocomplete': 'name'})
    username = StringField('Username', validators=[DataRequired(), Length(max=64)], render_kw={'autocomplete': 'username'})
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)], render_kw={'type': 'email', 'autocomplete': 'email'})
    phone = StringField('Phone number', validators=[DataRequired(), Length(max=20)], render_kw={'type': 'tel', 'autocomplete': 'tel'})
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, message='Use at least 6 characters.')],
                             render_kw={'autocomplete': 'new-password', 'minlength': 6})

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('Someone already has that username.')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError('That email already has an account.')


class DoctorProfileForm(FlaskForm):
    specialization = SelectField('Department', choices=list(DEPARTMENTS))
    bio = TextAreaField('About', validators=[Length(max=500)], render_kw={'rows': 3})


class NewDoctorForm(AccountForm, DoctorProfileForm):
    pass


class PatientProfileForm(FlaskForm):
    name = StringField('Full name', validators=[DataRequired(), Length(max=64)])
    phone = StringField('Phone number', validators=[Length(max=20)], render_kw={'type': 'tel'})
    address = StringField('Address', validators=[Length(max=200)])
    age = IntegerField('Age', validators=[Optional(), NumberRange(0, 120)], render_kw={'type': 'number', 'min': 0, 'max': 120})
    gender = SelectField('Gender', choices=[('', 'Prefer not to say'), ('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], validators=[Optional()])


class TreatmentForm(FlaskForm):
    diagnosis = StringField('Diagnosis', validators=[DataRequired(), Length(max=500)])
    notes = TextAreaField('Advice for the patient', validators=[Length(max=500)], render_kw={'rows': 3})
