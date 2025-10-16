
from django import forms
from .models import Product, Category, SubCategory, Brand

class ProductForm(forms.ModelForm):
    new_category = forms.CharField(required=False, widget=forms.TextInput(attrs={'class':'form-control'}))
    new_subcategory = forms.CharField(required=False, widget=forms.TextInput(attrs={'class':'form-control'}))
    new_brand = forms.CharField(required=False, widget=forms.TextInput(attrs={'class':'form-control'}))

    class Meta:
        model = Product
        fields = [
            'name', 'category', 'subcategory', 'brand',
            'desc', 'mark_price', 'discount_percent',
            'availability', 'total_quantity',
            'image', 'image2', 'image3'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'category': forms.Select(attrs={'class':'form-select'}),
            'subcategory': forms.Select(attrs={'class':'form-select'}),
            'brand': forms.Select(attrs={'class':'form-select'}),
            'desc': forms.Textarea(attrs={'class':'form-control', 'rows':4}),
            'mark_price': forms.NumberInput(attrs={'class':'form-control'}),
            'discount_percent': forms.NumberInput(attrs={'class':'form-control'}),
            'availability': forms.NumberInput(attrs={'class':'form-control'}),
            'total_quantity': forms.NumberInput(attrs={'class':'form-control'}),
            'image': forms.FileInput(attrs={'class':'form-control'}),
            'image2': forms.FileInput(attrs={'class':'form-control'}),
            'image3': forms.FileInput(attrs={'class':'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make dropdowns optional
        self.fields['category'].required = False
        self.fields['subcategory'].required = False
        self.fields['brand'].required = False

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get('category')
        new_category = cleaned_data.get('new_category')
        if not category and not new_category:
            raise forms.ValidationError("Please select or add a category.")

        subcategory = cleaned_data.get('subcategory')
        new_subcategory = cleaned_data.get('new_subcategory')
        if not subcategory and not new_subcategory:
            raise forms.ValidationError("Please select or add a subcategory.")

        brand = cleaned_data.get('brand')
        new_brand = cleaned_data.get('new_brand')
        if not brand and not new_brand:
            raise forms.ValidationError("Please select or add a brand.")

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)

        # Create new category if provided
        if self.cleaned_data.get('new_category'):
            category, _ = Category.objects.get_or_create(title=self.cleaned_data['new_category'])
            instance.category = category

        # Create new subcategory if provided
        if self.cleaned_data.get('new_subcategory'):
            category = instance.category  # Use selected or newly created category
            subcategory, _ = SubCategory.objects.get_or_create(
                title=self.cleaned_data['new_subcategory'], 
                category=category
            )
            instance.subcategory = subcategory

        # Create new brand if provided
        if self.cleaned_data.get('new_brand'):
            brand, _ = Brand.objects.get_or_create(title=self.cleaned_data['new_brand'])
            instance.brand = brand

        if commit:
            instance.save()
        return instance
