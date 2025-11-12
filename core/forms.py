from django import forms

class TranslateForm(forms.Form):
    text = forms.CharField(widget=forms.Textarea, required=False)
    image = forms.ImageField(required=False)
    source_lang = forms.CharField(max_length=10, required=False)
    target_lang = forms.CharField(max_length=10, required=True)
