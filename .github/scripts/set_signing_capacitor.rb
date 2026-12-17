# Capacitor iOS projesinde (App.xcodeproj) Release imzasını elle dağıtım imzasına çevirir,
# iPhone + iPad hedefler ve build numarasını ayarlar.
# Kullanım: ruby set_signing_capacitor.rb <App.xcodeproj> <team_id> <profile_name> <build_no> [sürüm]
require 'xcodeproj'

proj_path, team, profile, build_no, version = ARGV
version ||= '1.0'
project = Xcodeproj::Project.open(proj_path)
project.targets.each do |t|
  next unless t.name == 'App'
  t.build_configurations.each do |c|
    s = c.build_settings
    s['CODE_SIGN_STYLE'] = 'Manual'
    s['DEVELOPMENT_TEAM'] = team
    s['CODE_SIGN_IDENTITY'] = 'Apple Distribution'
    s['CODE_SIGN_IDENTITY[sdk=iphoneos*]'] = 'Apple Distribution'
    s['PROVISIONING_PROFILE_SPECIFIER'] = profile
    s['TARGETED_DEVICE_FAMILY'] = '1,2'        # iPhone + iPad
    s['CURRENT_PROJECT_VERSION'] = build_no
    s['MARKETING_VERSION'] = version
  end
  attrs = (project.root_object.attributes['TargetAttributes'] ||= {})
  (attrs[t.uuid] ||= {})['ProvisioningStyle'] = 'Manual'
  attrs[t.uuid]['DevelopmentTeam'] = team
  puts "App: manuel dağıtım imzası, iPhone+iPad, #{version} (#{build_no})"
end
project.save
