# IosTools
一些常用的ios开发者工具
ipa_redesign.py主要是ipa在加持正式证书不易安装时的便捷工具，可临加装测试证书来进行使用：
  安装依赖：xcode-select --install
  
  查看可用证书：python3 ipa_resigner.py --list-certificates
  
  执行重签名：python3 ipa_resigner.py \
    --ipa "/path/to/your/app.ipa" \
    --bundle-id "com.yourcompany.newapp" \
    --certificate "Apple Development: Your Name (TeamID)" \
    --profile "/path/to/your/profile.mobileprovision" \
    --output "/path/to/resigned_app.ipa"
    
  参数说明：
  --ipa: 原始IPA文件路径
    
  --bundle-id: 新的Bundle Identifier
    
  --certificate: 代码签名证书名称（在钥匙串中显示的名称）
    
  --profile: 新的描述文件路径(.mobileprovision)
    
  --output: 输出文件路径（可选）
    
  --list-certificates: 列出所有可用证书
