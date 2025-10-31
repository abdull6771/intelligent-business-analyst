#!/bin/bash

# GitHub Push Helper Script
# This script helps you push your project to GitHub

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 GitHub Push Helper for Intelligent Business Analyst"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "❌ Error: Not a git repository"
    echo "Run: git init"
    exit 1
fi

echo "✅ Git repository detected"
echo ""

# Display current status
echo "📊 Current Status:"
git log --oneline -1
echo ""
echo "📁 Files tracked: $(git ls-files | wc -l)"
echo "🌿 Current branch: $(git branch --show-current)"
echo ""

# Check if remote already exists
if git remote | grep -q "origin"; then
    echo "⚠️  Remote 'origin' already configured:"
    git remote get-url origin
    echo ""
    read -p "Do you want to change it? (y/N): " change_remote
    
    if [[ $change_remote =~ ^[Yy]$ ]]; then
        git remote remove origin
        echo "✅ Removed existing remote"
    else
        echo "📤 Pushing to existing remote..."
        git push -u origin main
        exit 0
    fi
fi

# Get GitHub repository URL
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📝 GitHub Repository Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Go to: https://github.com/new"
echo "2. Create a new repository (DO NOT initialize with README)"
echo "3. Copy the repository URL"
echo ""
echo "Example URLs:"
echo "  HTTPS: https://github.com/username/repo-name.git"
echo "  SSH:   git@github.com:username/repo-name.git"
echo ""

read -p "Enter your GitHub repository URL: " repo_url

# Validate URL
if [ -z "$repo_url" ]; then
    echo "❌ Error: No URL provided"
    exit 1
fi

# Add remote
echo ""
echo "🔗 Adding remote repository..."
git remote add origin "$repo_url"

if [ $? -eq 0 ]; then
    echo "✅ Remote added successfully"
else
    echo "❌ Failed to add remote"
    exit 1
fi

# Set branch name
echo ""
echo "🌿 Setting branch to 'main'..."
git branch -M main

# Push to GitHub
echo ""
echo "📤 Pushing to GitHub..."
echo ""
echo "⚠️  You will be prompted for credentials:"
echo "   Username: Your GitHub username"
echo "   Password: Your Personal Access Token (NOT your password)"
echo ""
echo "   Don't have a token? Create one at:"
echo "   https://github.com/settings/tokens"
echo ""

read -p "Press Enter to continue..."

git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "🎉 SUCCESS! Your project is now on GitHub!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "🌐 View your repository:"
    echo "   ${repo_url%.git}"
    echo ""
    echo "📝 Next steps:"
    echo "   1. Add a nice README with screenshots"
    echo "   2. Add topics/tags to your repository"
    echo "   3. Share your project!"
    echo ""
    echo "🔄 To push future changes:"
    echo "   git add ."
    echo "   git commit -m 'Your message'"
    echo "   git push"
    echo ""
else
    echo ""
    echo "❌ Push failed!"
    echo ""
    echo "Common issues:"
    echo "  - Wrong credentials (use Personal Access Token, not password)"
    echo "  - Repository doesn't exist on GitHub"
    echo "  - No internet connection"
    echo ""
    echo "Try again or see GITHUB_SETUP.md for detailed instructions"
    exit 1
fi
