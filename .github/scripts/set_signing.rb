# Unity Xcode projesinde Release imzasını elle (Manual) dağıtım imzasına çevirir.
# Kullanım: ruby set_signing.rb <Unity-iPhone.xcodeproj> <team_id> <profile_name>
require 'xcodeproj'

proj_path, team, profile = ARGV
project = Xcodeproj::Project.open(proj_path)
project.targets.each do |t|
  next unless %w[Unity-iPhone UnityFramework].include?(t.name)
  t.build_configurations.each do |c|
    s = c.build_settings
    s['CODE_SIGN_STYLE'] = 'Manual'
    s['DEVELOPMENT_TEAM'] = team
    s['CODE_SIGN_IDENTITY'] = 'Apple Distribution'
    s['CODE_SIGN_IDENTITY[sdk=iphoneos*]'] = 'Apple Distribution'
    s['PROVISIONING_PROFILE'] = ''
    s['PROVISIONING_PROFILE_SPECIFIER'] = t.name == 'Unity-iPhone' ? profile : ''
  end
  attrs = (project.root_object.attributes['TargetAttributes'] ||= {})
  (attrs[t.uuid] ||= {})['ProvisioningStyle'] = 'Manual'
  attrs[t.uuid]['DevelopmentTeam'] = team
  puts "#{t.name}: manuel dağıtım imzası ayarlandı"
end
project.save
