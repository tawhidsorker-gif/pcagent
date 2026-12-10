# Itachi Gaming Ai (V1.0.1) — Windows EXE বিল্ড গাইড

এই ফাইলগুলো দিয়ে আপনি GitHub Actions ব্যবহার করে কোনো জটিল সেটআপ ছাড়াই সরাসরি Windows-এর জন্য `ItachiGamingAi-V1.0.1.exe` তৈরি করতে পারবেন।

## GitHub-এ ফাইল রাখার নিয়ম

আপনার GitHub রিপোজিটরিতে নিচের ফাইলগুলো আপলোড করুন:
- `main.py` (রিপোজিটরির রুট ফোল্ডারে)
- `requirements.txt` (রিপোজিটরির রুট ফোল্ডারে)
- `.github/workflows/build-windows-exe.yml` (অর্থাৎ `build-windows-exe.yml` ফাইলটি `.github/workflows/` ফোল্ডারের ভেতরে রাখতে হবে)

## কীভাবে EXE ডাউনলোড করবেন

1. উপরের ফাইলগুলো GitHub রিপোজিটরিতে `main` (অথবা `master`) ব্রাঞ্চে পুশ বা আপলোড করুন।
2. GitHub-এ আপনার রিপোজিটরির **Actions** ট্যাবে যান।
3. **Build Windows EXE** ওয়ার্কফ্লো রান হওয়া শেষ হলে (সবুজ টিক চিহ্ন এলে) সেটিতে ক্লিক করুন।
4. নিচে **Artifacts** সেকশন থেকে `ItachiGamingAi-V1.0.1-Windows` ডাউনলোড করলেই ভেতরে `ItachiGamingAi-V1.0.1.exe` পেয়ে যাবেন।
