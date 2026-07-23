from django import forms
from .models import Lead


class LeadCaptureForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = ["name", "email", "phone", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your full name", "required": True}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+254 7XX XXX XXX"}),
            "message": forms.Textarea(attrs={"rows": 4, "placeholder": "Tell us what you're looking for..."}),
        }
