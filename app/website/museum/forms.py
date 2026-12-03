from django import forms

from .models import GuestbookEntry


class GuestbookForm(forms.ModelForm):
    # Champ piège : invisible pour les humains, rempli par les robots.
    website = forms.CharField(required=False, label="Ne pas remplir ce champ")

    class Meta:
        model = GuestbookEntry
        fields = ["name", "message"]
        labels = {
            "name": "Votre signature (facultatif)",
            "message": "Quelle réussite aimeriez-vous voir exposée en 2046 ?",
        }
        help_texts = {
            "name": "Un prénom, un pseudo… ou rien du tout.",
            "message": "500 caractères maximum.",
        }
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4, "maxlength": 500}),
        }

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Ce champ doit rester vide.")
        return ""

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 3:
            raise forms.ValidationError("Votre message est un peu court : 3 caractères minimum.")
        return message
