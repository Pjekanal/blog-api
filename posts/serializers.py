from rest_framework import serializers
from .models import Tag, Post, Comment

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]
        read_only_fields = ["id"]
        
    def validate_name(self, value):
        
        cleaned_name = value.strip()
        
        if not cleaned_name:
            raise serializers.ValidationError("Name cannot be blank.")
        
        return cleaned_name.lower()
        

class PostSerializer(serializers.ModelSerializer):
    tags = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.all(),
        allow_empty=False,
    )
    user = serializers.StringRelatedField(read_only=True)
    slug = serializers.SlugField(read_only=True)
    class Meta:
        model = Post
        fields = ["id", "tags", "user", "title", "slug", "status", "content", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
        
    def validate_title(self, value):
        
        cleaned_title = value.strip()
        
        if not cleaned_title:
            raise serializers.ValidationError("Title cannot be blank.")
        
        return cleaned_title
    
    def validate_content(self, value):
        
        cleaned_content = value.strip()
        
        if not cleaned_content:
            raise serializers.ValidationError("Content cannot be empty.")
        
        return cleaned_content
    
    
    def validate_tags(self, value):
        
        if not value:
            raise serializers.ValidationError("At least one valid tag must be selected.")
        
        return value
    
        
class CommentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    post = serializers.PrimaryKeyRelatedField(
        queryset= Post.objects.all()
    )
    class Meta:
        model = Comment
        fields = ["id", "user", "post", "content", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_content(self, value):
        
        cleaned_content = value.strip()
        
        if not cleaned_content:
            raise serializers.ValidationError("Comment content cannot be blank or empty.")
        
        return cleaned_content
    
    def validate_post(self, value):
        
        if value.status == Post.Status.DRAFT:
            raise serializers.ValidationError("Comments cannot be added to a draft post. The post must be published.")
        
        return value