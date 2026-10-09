function [BX, BY, BZ, xp, yp, zp] = loop_coil_field(radius, I, flag_2d, center, normal, xp, yp, zp)
%  Uses a biot-savart to evaluate the magnetic field of a circular (or elliptical) loop
%  coil.  By default the coil is centered at the origin in the X-Z plane (normal along +Y).
%
% INPUTS:
%   radius - Radius of the coil (scalar, or [x-radius, z-radius] for an ellipse in the
%            coil's local frame).
%   I - current in the coil
%   flag_2d (optional) - only compute magnetic field in the plane z = 0 (for faster
%            computation), unless zp is specified.  Default 0.
%   center (optional) - [x y z] location of the coil center.  Default [0 0 0].
%   normal (optional) - [x y z] vector normal to the coil plane (sets orientation and
%            current direction by the right-hand rule).  Default [0 1 0].
%   xp, yp, zp (optional) - vectors of coordinates at which the field is evaluated.
%            Default is 51 points spanning +/- 2*max(radius), centered on the origin.
%
% OUTPUTS:
%   BX,BY,BZ - components of magnetic field vector, size [length(yp), length(xp), length(zp)]
%   xp,yp,zp - locations at which the magnetic field vector was evaluated
%   figure containing plots of the magnetic field in the slice closest to z = 0.  The red 'x'
%   markers are the coil's points (after applying center and normal) projected onto the x-y
%   plane, so a tilted or off-plane coil appears as its projection, not its intersection with the slice.
%
% Contributions from https://www.mathworks.com/matlabcentral/fileexchange/42329-magnetic-field-of-a-circular-current-loop-using-biot-savart-s-law
% and Peder E. Z. Larson

if length(radius) == 1
    radius = [radius,radius];
end

if nargin < 3 || isempty(flag_2d)
    flag_2d = 0;
end
if nargin < 4 || isempty(center)
    center = [0 0 0];
end
if nargin < 5 || isempty(normal)
    normal = [0 1 0];
end

%-------------------------------------------------------------------------%
%---Coil geometry: built in the X-Z plane, then rotated and translated ---%
%-------------------------------------------------------------------------%

N=25;   % No of points on the coil
u0=1;   % for simplicity, u0 is taken as 1 (permitivity)
phi=linspace(-pi/2, 3*pi/2, N); % For describing a circle (coil); first and last points coincide

C = [radius(1)*cos(phi); zeros(1,N); radius(2)*sin(phi)];

% Rotation taking the default normal (+Y) to the requested normal
n = normal(:)/norm(normal);
y0 = [0; 1; 0];
v = cross(y0, n);
c = dot(y0, n);
if norm(v) < 1e-12
    if c > 0
        Rot = eye(3);
    else
        Rot = diag([1 -1 -1]);  % 180 degree rotation about X
    end
else
    vx = [0 -v(3) v(2); v(3) 0 -v(1); -v(2) v(1) 0];
    Rot = eye(3) + vx + vx^2/(1+c);
end
C = Rot*C + center(:);

mid = 0.5*(C(:,1:end-1) + C(:,2:end));  % segment midpoints (3 x N-1)
dl = diff(C, 1, 2);                      % current elements (3 x N-1)

%-------------------------------------------------------------------------%
%---Evaluation grid -------------------------------------------------------%
%-------------------------------------------------------------------------%

max_plot = max(radius)*2;
Nplot = 51;

if nargin < 6 || isempty(xp)
    xp = linspace(-max_plot,max_plot, Nplot);
end
if nargin < 7 || isempty(yp)
    yp = linspace(-max_plot,max_plot, Nplot);
end
if nargin < 8 || isempty(zp)
    if flag_2d == 1
        zp = 0;
    else
        zp = linspace(-max_plot,max_plot, Nplot);
    end
end

[X, Y, Z] = meshgrid(xp, yp, zp);
BX = zeros(size(X)); BY = BX; BZ = BX;

for k = 1:numel(X)
    % R is the vector from each current element to the field point
    R = [X(k); Y(k); Z(k)] - mid;
    Rmag = sqrt(sum(R.^2, 1));
    curl_dl_R = cross(dl, R);

    % Biot-Savart law
    B = sum((I*u0./(4*pi*Rmag.^3)) .* curl_dl_R, 2);
    BX(k) = B(1);
    BY(k) = B(2);
    BZ(k) = B(3);
end

Bmag = sqrt(BX.^2+BY.^2+BZ.^2);

[~,Iz] = min(abs(zp));

figure
subplot(221)
contour(xp,yp,BX(:,:,Iz),50), colorbar
hold on, h = plot(C(1,:), C(2,:), 'rx'); hold off
legend(h, 'Coil (projected on x-y)', 'Location', 'best')
title('B_X')
xlabel('x'), ylabel('y')
subplot(222)
contour(xp,yp,BY(:,:,Iz),50), colorbar
hold on, h = plot(C(1,:), C(2,:), 'rx'); hold off
legend(h, 'Coil (projected on x-y)', 'Location', 'best')
xlabel('x'), ylabel('y')
title('B_Y')
subplot(223)
contour(xp,yp,BZ(:,:,Iz),50), colorbar
hold on, h = plot(C(1,:), C(2,:), 'rx'); hold off
legend(h, 'Coil (projected on x-y)', 'Location', 'best')
xlabel('x'), ylabel('y')
title('B_Z')
subplot(224)
contour(xp,yp,Bmag(:,:,Iz),50), colorbar
hold on
sx = 1:4:length(xp); sy = 1:4:length(yp);
quiver(xp(sx),yp(sy),BX(sy,sx,Iz), BY(sy,sx,Iz))
h = plot(C(1,:), C(2,:), 'rx');
hold off
legend(h, 'Coil (projected on x-y)', 'Location', 'best')
xlabel('x'), ylabel('y')
title('|B|')
