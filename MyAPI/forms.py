from django.forms import ModelForm
from . models import GasLeakAlert

class MyForm(ModelForm):
	class Meta:
		model=GasLeakAlert
		fields = '__all__'
		#exclude = 'firstname'