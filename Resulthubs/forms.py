from django import forms

class ResultUploadForm(forms.Form):
    file = forms.FileField()
