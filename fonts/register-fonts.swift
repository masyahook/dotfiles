// Registers every Nerd Font in ~/Library/Fonts with macOS for the current user.
// Brew's font casks copy files there, but macOS may not pick them up on its own.
import CoreText
import Foundation

let dir = URL(fileURLWithPath: NSHomeDirectory() + "/Library/Fonts")
let fonts = try FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil)
	.filter { $0.lastPathComponent.contains("NerdFont") }
guard !fonts.isEmpty else { fatalError("No Nerd Font files found in \(dir.path)") }

for url in fonts {
	var error: Unmanaged<CFError>?
	if !CTFontManagerRegisterFontsForURL(url as CFURL, .user, &error) {
		let err = error!.takeRetainedValue()
		// Code 105 = already registered, which is fine on re-runs.
		if CFErrorGetCode(err) != 105 { fatalError("\(url.lastPathComponent): \(err)") }
	}
}
print("Registered \(fonts.count) Nerd Font files")
