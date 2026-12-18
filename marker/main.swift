import AppKit
// usage: mark in.png out.png scale label,x,y,w,h ...   (top-left origin, CSS px)
let a=CommandLine.arguments
let src=NSBitmapImageRep(data:try! Data(contentsOf:URL(fileURLWithPath:a[1])))!
let W=src.pixelsWide,H=src.pixelsHigh,k=CGFloat(Double(a[3])!)
let rep=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:W,pixelsHigh:H,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
NSGraphicsContext.current=NSGraphicsContext(bitmapImageRep:rep)
src.draw(in:NSRect(x:0,y:0,width:W,height:H))
let color=InkPalette.colors[0]
for s in a.dropFirst(4){ let f=s.split(separator:","); let n=f[1...].map{CGFloat(Double($0)!)*k}
 let p:CGFloat=6*k
 let r=CGRect(x:n[0]-p,y:CGFloat(H)-n[1]-n[3]-p,width:n[2]+2*p,height:n[3]+2*p)
 let path=InkShape.box(r).bezierPath(); path.lineJoinStyle = .round
 path.lineWidth=(InkPalette.width+1.5)*k; NSColor.black.withAlphaComponent(0.55).setStroke(); path.stroke()
 path.lineWidth=InkPalette.width*k; color.setStroke(); path.stroke()
 let d=28*k, c=CGRect(x:r.minX-d/2,y:r.maxY-d/2,width:d,height:d); color.setFill(); NSBezierPath(ovalIn:c).fill()
 let t=NSAttributedString(string:String(f[0]),attributes:[.font:NSFont.boldSystemFont(ofSize:18*k),.foregroundColor:NSColor.white]); let z=t.size()
 t.draw(at:CGPoint(x:c.midX-z.width/2,y:c.midY-z.height/2)) }
try! rep.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:a[2]))
